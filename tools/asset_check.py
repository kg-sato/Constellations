"""Does every asset the game uses really load? Edit mode, changes nothing (28 December: the airship's pier stood black because its picture did not load,
and no gate noticed). tools/asset_ids.py looks at the numbers only, this one asks Roblox for the things themselves.
    python tools/studio_lock.py --side <name> -- python tools/asset_check.py          about three minutes; not beside a film that is being measured
Takes the ids of all instances in the open place (meshes, texture maps, pictures, sounds, animations, particles, beams, skies) and all ids in src/, asks
for each through ContentProvider:PreloadAsync, and for those that fail or give no answer in 60 s a second time under another address, because Studio
remembers a failure. Prints each that fails twice: its kind, where it is used and its line in the upload logs. Exit code 1 when one does.
Not seen: ids that a script puts together while it runs, and a picture that Studio still has from before it was taken down."""
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from asset_ids import NOT_ASSETS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
# _G.AssetCheck stays from one call to the next: found = kind .. id -> { n, first places }, said = kind .. id -> the answer
COLLECT = r"""
local MAPS = { "ColorMap", "NormalMap", "MetalnessMap", "RoughnessMap" }
local PROPS = {
	MeshPart = { Mesh = { "MeshId" }, Image = { "TextureID" } }, SpecialMesh = { Mesh = { "MeshId" }, Image = { "TextureId" } }, FileMesh = { Mesh = { "MeshId" }, Image = { "TextureId" } },
	SurfaceAppearance = { Image = MAPS }, MaterialVariant = { Image = MAPS }, TerrainDetail = { Image = MAPS },
	Decal = { Image = { "Texture" } }, Texture = { Image = { "Texture" } }, ParticleEmitter = { Image = { "Texture" } }, Beam = { Image = { "Texture" } }, Trail = { Image = { "Texture" } },
	ImageLabel = { Image = { "Image" } }, ImageButton = { Image = { "Image", "HoverImage", "PressedImage" } }, ScrollingFrame = { Image = { "TopImage", "MidImage", "BottomImage" } },
	Sky = { Image = { "SkyboxBk", "SkyboxDn", "SkyboxFt", "SkyboxLf", "SkyboxRt", "SkyboxUp", "SunTextureId", "MoonTextureId" } },
	Sound = { Sound = { "SoundId" } }, Animation = { Animation = { "AnimationId" } }, ClickDetector = { Image = { "CursorIcon" } }, CharacterMesh = {},
	Shirt = { Image = { "ShirtTemplate" } }, Pants = { Image = { "PantsTemplate" } }, ShirtGraphic = { Image = { "Graphic" } },
}
local found, n = {}, 0
for _, s in { "Workspace", "ReplicatedStorage", "ReplicatedFirst", "ServerStorage", "ServerScriptService", "StarterGui", "StarterPack", "StarterPlayer", "Lighting", "SoundService", "MaterialService" } do
	for _, d in game:GetService(s):GetDescendants() do
		n += 1
		local where = d:GetFullName()
		local function add(kind, value, name)
			local id = string.match(tostring(value), "%d%d%d%d%d+")
			if id then
				local f = found[kind .. id] or { n = 0, at = {} }
				found[kind .. id] = f
				f.n += 1
				if #f.at < 3 then
					table.insert(f.at, where .. "." .. name)
				end
			end
		end
		for kind, names in PROPS[d.ClassName] or {} do
			for _, name in names do
				add(kind, (d :: any)[name], name)
			end
		end
		for name, value in d:GetAttributes() do -- a picture's id kept for a script
			if type(value) == "string" and string.find(value, "^rbxassetid://%d+$") then
				add("Image", value, "@" .. name)
			end
		end
	end
end
local list = {}
for key in found do table.insert(list, key) end
_G.AssetCheck = { found = found, list = list, said = {}, left = 0 }
return "FOUND " .. n .. " " .. #list"""
LIST = 'return "LIST " .. table.concat(_G.AssetCheck.list, " ", %d, math.min(%d, #_G.AssetCheck.list))'       # an answer is cut off at 100,000 characters
# a fresh instance for every id: an answer then belongs to one picture, and not to all that hangs under a model
ASK = r"""
local A, C, list = _G.AssetCheck, game:GetService("ContentProvider"), string.split("%s", " ")
A.left = #list
for _, key in list do
	A.said[key] = nil
	task.spawn(function()
		local kind, id = string.match(key, "(%%a+)(%%d+)")
		local url = "%s" .. id
		local x = if kind == "Mesh" then Instance.new("SpecialMesh") elseif kind == "Sound" then Instance.new("Sound") elseif kind == "Animation" then Instance.new("Animation") else Instance.new("Decal")
		if kind == "Mesh" then (x :: any).MeshId = url elseif kind == "Sound" then (x :: any).SoundId = url elseif kind == "Animation" then (x :: any).AnimationId = url else (x :: any).Texture = url end
		local said = "None"
		local ok, err = pcall(C.PreloadAsync, C, { x }, function(_, status) said = status.Name end)
		if kind == "Sound" then -- PreloadAsync says Success to a sound that is not there: it has to be loaded, and that needs a place in the tree (CoreGui is not saved)
			(x :: any).Volume, x.Parent = 0, game:GetService("CoreGui")
			local t = os.clock()
			repeat task.wait(0.1) until (x :: any).IsLoaded or C:GetAssetFetchStatus(url) == Enum.AssetFetchStatus.Failure or os.clock() - t > 40
			said = if (x :: any).IsLoaded then "Success" else "not loaded"
		end
		if said ~= "Success" and ok then
			said ..= " (" .. C:GetAssetFetchStatus(url).Name .. ")"
		end
		A.said[key] = if ok then said else tostring(err)
		A.left -= 1
		x:Destroy()
	end)
end
return 1"""
READ = """local r = {} for _, key in string.split("%s", " ") do local s = _G.AssetCheck.said[key] if s ~= "Success" then table.insert(r, key .. "=" .. (s or "no answer")) end end
return "LEFT " .. _G.AssetCheck.left .. " | " .. table.concat(r, ";")"""
WHERE = """local f = _G.AssetCheck.found["%s"] return if f then "USED " .. f.n .. " x, " .. table.concat(f.at, ", ") else "USED"
"""


def in_code():
    """kind + id -> [file:line, ...] of every id in src/"""
    out = {}
    for f in sorted(ROOT.glob("src/**/*.luau")):
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for q in re.findall(r"(?<![\w.])\d{9,17}(?![\w.])", re.sub(r"StartUnix = \d+", "", line)):
                if q not in NOT_ASSETS:
                    out.setdefault(("Sound" if f.name == "AudioConfig.luau" else "Animation" if "nim" in line and "Id" in line else "Image") + q, []).append(f"{f.relative_to(ROOT).as_posix()}:{i}")
    return out


def logged(number):
    """its lines in the upload logs"""
    out = []
    for f in sorted(ROOT.glob("assets/**/*.json")):
        if f.name in ("uploads.json", "ids.json"):
            for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if re.search(rf"(?<!\d){number}(?!\d)", line):
                    out.append(f"{f.relative_to(ROOT).as_posix()}:{i}")
    return out


def ask(keys, address, batch):
    """-> {key: what was said} of those that did not load"""
    bad = {}
    for a in range(0, len(keys), batch):
        part = " ".join(keys[a:a + batch])
        studio.run(ASK % (part, address))
        said, t0 = "", time.time()
        while time.time() - t0 < 60:
            said = studio.run(READ % part)
            if "LEFT 0 " in said:
                break
            time.sleep(1)
        m = re.search(r"LEFT -?\d+ \| ?([^\n]*)", said)
        if not m:
            sys.exit("Studio does not answer: " + said[-300:])
        bad.update(x.split("=", 1) for x in m[1].strip().strip('"').split(";") if "=" in x)
        print(f"  {min(a + batch, len(keys))} of {len(keys)} asked, {len(bad)} did not load", flush=True)
    return bad


def main():
    if studio.playing():
        sys.exit("Studio is in Play: this one is for Edit mode")
    m = re.search(r"FOUND (\d+) (\d+)", studio.run(COLLECT))
    if not m:
        sys.exit("Studio does not answer")
    code, place = in_code(), []
    for a in range(1, int(m[2]) + 1, 2000):
        place += re.search(r"LIST ([\w ]+)", studio.run(LIST % (a, a + 1999)))[1].split()
    if len(place) != int(m[2]):
        sys.exit(f"only {len(place)} of the place's {m[2]} assets came through")
    keys = sorted({*place, *code})
    kinds = {k: sum(1 for x in keys if x.startswith(k)) for k in ("Mesh", "Image", "Sound", "Animation")}
    print(f"{len(keys)} assets ({', '.join(f'{n} {k}' for k, n in kinds.items())}): {len(place)} in {m[1]} instances of the place, {len(code)} in src/", flush=True)
    bad = ask(keys, "rbxassetid://", 200)
    if bad:
        print("once more, under the other address:", flush=True)
        time.sleep(5)
        first, bad = bad, ask(sorted(bad), "https://www.roblox.com/asset/?id=", 50)
        report("STUDIO ONLY (Roblox has it, this Studio remembers a failure from before: right again after a restart)", {k: v for k, v in first.items() if k not in bad}, code)
        report("FAILS", bad, code)
    studio.run("_G.AssetCheck = nil return 1")
    print(f"ASSETS {'FAIL' if bad else 'PASS'}: {len(keys)} asked, {len(bad)} do not load")
    sys.exit(1 if bad else 0)


def report(word, rows, code):
    for key, said in sorted(rows.items()):
        number = re.search(r"\d+", key)[0]
        used = re.search(r"USED ?([^\n\"]*)", studio.run(WHERE % key))[1]
        print(f"{word} {key[:-len(number)]} {number}: {said} | used: {'; '.join(x for x in (used, ', '.join(code.get(key, [])[:5])) if x)} | logged: {', '.join(logged(number)) or 'nowhere'}")


if __name__ == "__main__":
    main()
