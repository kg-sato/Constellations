"""Edit mode: put models with their light in a picture (tools/art/softkit.py) into the place. Run it in the queue:

  python tools/studio_lock.py <name> -- python tools/soft_swap.py WindTunnel|Props [Model ...] [--no-insert | --models-only] [--drop Model ...]
  python tools/soft_swap.py WindTunnel|Props [Model ...] --wait      (no lock) after a run that uploaded pictures: until Roblox has passed them; then run it again

A run that uploads new pictures stops before it touches the place: a picture that Studio asks for before Roblox has passed it stays black in that Studio until a
restart (the pier of the airship, 2026-12-28). So: run it, run --wait without the lock, run it again. A picture that did not change is never uploaded again.

WindTunnel = assets/models/WindTunnel -> ReplicatedStorage.Assets.WindTunnel.<Model>, which src/client/Flight/WindTunnel.luau clones;
Props = assets/models/HubSoft -> ReplicatedStorage.Assets.Props.<Model>, for the hub. <Model>.glb, .json and .png make one model; only files that
changed are uploaded (ids and check sums: ids.json beside them, every asset also in assets/uploads.json). A part whose "picture" names another
file shows that one. By the kind of a part in the .json:
paint = the picture as its TextureID, also right in a ViewportFrame; tint = the picture in a SurfaceAppearance, whose Color the game sets;
glow = Neon in its own colour. --drop takes models out of the place. --models-only uploads the .glb files and touches no Studio (their pictures go
through Studio): the next run without it does the rest."""
import concurrent.futures, hashlib, json, os, pathlib, re, socket, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "art"))
import jsonlock, studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACKS = {"WindTunnel": ROOT / "assets" / "models" / "WindTunnel", "Props": ROOT / "assets" / "models" / "HubSoft"}

STAGE = r"""
local assets = game:GetService("ReplicatedStorage").Assets
local box = game:GetService("ServerStorage").AssetInbox:FindFirstChild("__NAME__")
assert(box, "insert missing")
local info = game:GetService("HttpService"):JSONDecode(__INFO__)
local folder = assets:FindFirstChild("__PACK__") or Instance.new("Folder")
folder.Name = "__PACK__"
folder.Parent = assets
local model = Instance.new("Model")
model.Name = "__ID__"
local tris = 0
for _, p in info.parts do
	local part = box:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local s, c = p.size, p.centre
	assert((part.Size - Vector3.new(s[1], s[2], s[3])).Magnitude < 0.05 + 0.01 * part.Size.Magnitude, "size of " .. p.name .. ": " .. tostring(part.Size))
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, p.shadow == true
	part.RenderFidelity = Enum.RenderFidelity.Precise
	part.Material = if p.kind == "glow" then Enum.Material.Neon else Enum.Material.SmoothPlastic
	part.Color = if p.color then Color3.fromRGB(p.color[1], p.color[2], p.color[3]) else Color3.new(1, 1, 1)
	for _, ch in part:GetChildren() do
		if ch:IsA("SurfaceAppearance") or ch:IsA("Attachment") then ch:Destroy() end
	end
	part.TextureID = if p.kind == "paint" then p.id or "__PNG__" else ""
	if p.kind == "tint" then
		local skin = Instance.new("SurfaceAppearance")
		skin.Name, skin.ColorMap, skin.AlphaMode = "Skin", "__PNG__", Enum.AlphaMode.Overlay
		if p.color then skin.Color = Color3.fromRGB(p.color[1], p.color[2], p.color[3]) end
		skin.Parent = part
	end
	for _, a in info.attachments or {} do -- named spots, in the model's own space
		if a.part == p.name then
			local at = Instance.new("Attachment")
			at.Name, at.Position, at.Parent = a.name, part.CFrame:PointToObjectSpace(Vector3.new(a.at[1], a.at[2], a.at[3])), part
		end
	end
	part:SetAttribute("Kind", p.kind)
	for k, v in p.attributes or {} do part:SetAttribute(k, v) end
	part.Parent = model
	tris += p.tris
end
model.WorldPivot = CFrame.new()
model:SetAttribute("Tris", tris)
model:SetAttribute("AssetId", "__AID__")
if "__PACK__" == "Props" then model:SetAttribute("HubProp", true) end
for k, v in info.attributes or {} do model:SetAttribute(k, if type(v) ~= "table" then v elseif v[3] then Vector3.new(v[1], v[2], v[3]) else Vector2.new(v[1], v[2])) end
local old = folder:FindFirstChild("__ID__")
if old then old:Destroy() end
model.Parent = folder
box:Destroy()
local _, size = model:GetBoundingBox()
return string.format("OK %d parts, %d triangles, %.1f x %.1f x %.1f", #model:GetChildren(), tris, size.X, size.Y, size.Z)
"""


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16]


def glb(f, pack):
    """the asset id of a model"""
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(f.relative_to(ROOT)), "--name", f"Constellation_{pack}_{f.stem}",
                          "--desc", "Constellation: model for the training"], capture_output=True, text=True, cwd=ROOT)
    line = [s for s in res.stdout.splitlines() if s.startswith("{")]
    if res.returncode or not line:
        raise SystemExit(f"UPLOAD FAILED {f.name} " + res.stdout[-300:] + res.stderr[-300:])
    return json.loads(line[-1])["assetId"]


def pictures(files):
    """{file: "rbxassetid://..."} through Studio, which makes an Image: a Decal's id shows nothing on a mesh"""
    if not files:
        return {}
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    folder = files[0].parent
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(folder)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = {}
    try:
        time.sleep(1.2)
        for i in range(0, len(files), 3):
            urls = {f"http://127.0.0.1:{port}/{f.name}": f for f in files[i:i + 3]}
            res = studio.call("upload_image", {"imagePaths": list(urls)})
            for url, f in urls.items():
                m = re.search(re.escape(url) + r'"\s*:\s*"(rbxassetid://\d+)"', res)
                if not m:
                    raise SystemExit(f"UPLOAD FAILED {f.name} " + res[-300:])
                out[f] = m.group(1)
    finally:
        srv.terminate()
    rows = [{"file": str(f.relative_to(ROOT)), "type": "Image", "assetId": i.split("/")[-1], "name": f.stem, "time": time.strftime("%Y-%m-%d %H:%M")} for f, i in out.items()]
    jsonlock.update(str(ROOT / "assets" / "uploads.json"), lambda d: d + rows, [])
    return out


def ready(got, minutes=12):
    """waits until Roblox has passed every new picture, asking Roblox itself and not Studio: Studio remembers a picture it could not get. Three minutes were
    too few for the pier of the airship, which stands in the Edit view and was drawn at once: it stood black twice (2026-12-28). Without the key: five minutes"""
    import oc_upload
    key = os.environ.get("ROBLOX_API_KEY")
    if not key:
        print("no ROBLOX_API_KEY: waiting 5 minutes for Roblox to have the pictures ready", flush=True)
        time.sleep(300)
        return
    left, t0 = {f.name: i.split("/")[-1] for f, i in got.items()}, time.time()
    print("waiting until Roblox has passed", len(left), "pictures", flush=True)
    time.sleep(45)
    while left and time.time() - t0 < minutes * 60:
        for name, i in list(left.items()):
            try:
                _, body = oc_upload.call(f"https://apis.roblox.com/assets/v1/assets/{i}", key)
                d = json.loads(body) if isinstance(body, (str, bytes)) else body
                if d.get("moderationResult", {}).get("moderationState") == "Approved" and d.get("state") == "Active":
                    del left[name]
                elif d.get("moderationResult", {}).get("moderationState") == "Rejected":
                    raise SystemExit(f"Roblox refused the picture {name} ({i})")
            except (OSError, ValueError, AttributeError) as e:
                print("  asking about", name, "failed:", str(e)[:80], flush=True)
        if left:
            time.sleep(15)
    if left:
        raise SystemExit("Roblox has not passed these pictures after %d minutes: %s. Nothing was put into the place; run the tool again later" % (minutes, ", ".join(left)))
    time.sleep(60)                                                   # passed is not yet served everywhere
    print("pictures ready after", round(time.time() - t0), "s", flush=True)


def main():
    args = sys.argv[1:]
    pack = args[0]
    folder = PACKS[pack]
    drop = args[args.index("--drop") + 1:] if "--drop" in args else []
    names = [a for a in args[1:len(args) - len(drop)] if not a.startswith("--")] or ([] if drop else [f.stem for f in sorted(folder.glob("*.json")) if f.with_suffix(".glb").exists() and f.name != "ids.json"])
    offline = "--models-only" in args
    if "--wait" in args:                                             # no Studio: until Roblox has passed the pictures of these models
        ids = json.loads((folder / "ids.json").read_text(encoding="utf-8"))
        ready({folder / f"{n}.png": ids[n]["png"] for n in names if ids.get(n, {}).get("png")})
        return
    if not offline and studio.playing():
        raise SystemExit("Studio is in Play: someone is testing. Try again later.")
    log = folder / "ids.json"
    ids = json.loads(log.read_text(encoding="utf-8")) if log.exists() else {}
    want, png, info = {}, [], {}
    for n in names:
        g, p = folder / f"{n}.glb", folder / f"{n}.png"
        want[n] = {"glb": sha(g), "png": sha(p) if p.exists() else None}
        info[n] = json.loads((folder / f"{n}.json").read_text(encoding="utf-8"))
        for q in {n if want[n]["png"] else None, *(q.get("picture") for q in info[n]["parts"])} - {None}:
            f = folder / f"{q}.png"
            if f not in png and ids.get(q, {}).get("png_sha") != sha(f):
                png.append(f)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        new = {n: pool.submit(glb, folder / f"{n}.glb", pack) for n in names if ids.get(n, {}).get("glb_sha") != want[n]["glb"]}
        got = {} if offline else pictures(png)
        new = {n: f.result() for n, f in new.items()}
    for n in names:
        row = ids.setdefault(n, {})
        if n in new:
            row.update(glb=new[n], glb_sha=want[n]["glb"])
    for f in got:
        ids.setdefault(f.stem, {}).update(png=got[f], png_sha=sha(f))
    mine = {n: ids[n] for n in {*names, *(f.stem for f in got)}}
    jsonlock.update(str(log), lambda d: {**d, **mine}, {})
    print("uploaded", len(new), "models,", len(got), "pictures", flush=True)
    if offline or "--no-insert" in args:
        return
    if got:  # Roblox needs a while for a new picture. Asked for earlier, it stays black in this Studio until a restart, and the same file gets the same id again (2026-12-23)
        raise SystemExit("new pictures are uploaded and not yet in the place. Wait for Roblox WITHOUT the lock:  python tools/soft_swap.py %s %s --wait\nthen run this again in the queue" % (pack, " ".join(names)))
    studio.run('local s = game:GetService("ServerStorage") local f = s:FindFirstChild("AssetInbox") or Instance.new("Folder") f.Name = "AssetInbox" f.Parent = s return 1')
    bad = 0
    for n in names:
        box = f"Soft_{n}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{box}") if o then o:Destroy() end return 1')
        for _ in range(6):                                          # a fresh upload can still be in the works
            out = str(studio.call("insert_asset", {"assetId": str(ids[n]["glb"]), "assetName": box, "assetType": "Model", "parentPath": "game.ServerStorage.AssetInbox"}))
            if '"status":"error"' not in out:
                break
            time.sleep(8)
        for q in info[n]["parts"]:
            if "picture" in q:
                q["id"] = ids[q["picture"]]["png"]
        code = STAGE.replace("__NAME__", box).replace("__PACK__", pack).replace("__ID__", n).replace("__AID__", str(ids[n]["glb"])).replace("__PNG__", ids[n].get("png") or "")
        out = studio.run(code.replace("__INFO__", studio.lstr(json.dumps(info[n]))))
        print("%-18s %s" % (n, out[-300:]), flush=True)
        bad += "OK " not in out
    for n in drop:
        print("dropped", n, studio.run(f'local o = game:GetService("ReplicatedStorage").Assets["{pack}"]:FindFirstChild("{n}") if o then o:Destroy() return "yes" end return "was not there"')[-60:])
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
