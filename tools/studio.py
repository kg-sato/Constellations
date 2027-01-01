"""Coordinator-only Studio helper for Constellation (wraps Documents/Roblox/tools/studio_live.py; never call from subagents).
  python tools/studio.py luau <file.luau> [Edit|Server|Client]     run a Luau file, print the result
  python tools/studio.py eval "<luau code>" [Edit|Server|Client]   run inline code
  python tools/studio.py sync [filter ...]                         push src/ into the open place (Edit), see MAP below
  python tools/studio.py call <tool> '<json>'                      any Studio MCP tool (save_place, screen_capture, ...)
src mapping (Rojo-like): *.server.luau -> Script, *.client.luau -> LocalScript, other *.luau -> ModuleScript, folders -> Folder."""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, pathlib, threading, time

ROOT = pathlib.Path(__file__).resolve().parents[1]           # Games/Constellation (this repo)
LIVE = pathlib.Path(r"C:\Users\kgsat\Documents\Roblox\tools\studio_live.py")
os.environ.setdefault("STUDIO_PLACE", "Constellation.rbxl")

MAP = [  # (src folder relative to ROOT/src, Studio parent path, folder created under the parent or "" for the parent itself)
    ("shared/Config", "ReplicatedStorage", "Config"),
    ("shared", "ReplicatedStorage", "Shared"),               # shared/*.luau + shared/UI/*
    ("server/Core", "ServerScriptService", "Core"),
    ("server/Systems", "ServerScriptService", "Systems"),
    ("server/Tests", "ServerScriptService", "Tests"),
    ("server/WorldBuilder", "ServerStorage", "WorldBuilder"),  # baked in Edit by the coordinator, not run at runtime
    ("server", "ServerScriptService", ""),                    # ServerBootstrap.server.luau, ProfileStore.luau
    ("client", "StarterPlayer.StarterPlayerScripts", ""),
    ("first", "ReplicatedFirst", ""),                       # Day 17: LoadingScreen.client.luau
]
SKIP = {"shared": {"Config"}, "server": {"Core", "Systems", "Tests", "WorldBuilder"}}


# {"1": studio id, "2": a second Studio's}; STUDIO_LANE says which one a tool talks to. Tried on 2026-12-27: one Roblox account can have a place open only
# once, so a second Studio on the same place throws the first one out; it needs a local copy of the place, and 4 GB of memory more
LANES = ROOT / "qa" / "studio_lanes.json"
if LANES.exists():
    os.environ["STUDIO_ID"] = json.loads(LANES.read_text(encoding="utf-8")).get(os.environ.get("STUDIO_LANE", "1"), "")  # for studio_live.py


def pick(found):
    """the Studio of this tool's lane: two may be open (2026-12-27); without the list the one that has a place open"""
    want = json.loads(LANES.read_text(encoding="utf-8")).get(os.environ.get("STUDIO_LANE", "1")) if LANES.exists() else None
    if want and want not in [s["id"] for s in found]:
        if os.environ.get("STUDIO_LANE", "1") != "1":
            raise SystemExit("the second Studio is not open")
        want = None
    return want or ([s for s in found if s.get("mode") != "Unavailable"] or found)[0]["id"]


_mine = threading.local()  # one open MCP session a thread: a new server for every call cost 0.5 s, an open one answers in 0.08 s


def keep(tool, args):
    """one tool call over this thread's open session; the text studio_live.py would have printed, or None if it fails twice"""
    for _ in range(2):
        try:
            if getattr(_mine, "p", None) is None:
                sys.path.insert(0, str(LIVE.parent))
                import studio_live
                _mine.p, _mine.rpc = studio_live.session()
                found = []
                for _ in range(40):  # the plugin attaches a moment after the server starts
                    r = _mine.rpc("tools/call", {"name": "list_roblox_studios", "arguments": {}})
                    found = json.loads(r["result"]["content"][0]["text"]).get("studios", [])
                    if found:
                        break
                    time.sleep(0.5)
                _mine.id = pick(found)
            r = _mine.rpc("tools/call", {"name": tool, "arguments": {"studio_id": _mine.id, **args}})
            out = []
            for c in r["result"].get("content", []):
                if c.get("type") == "image":
                    to = os.environ.get("STUDIO_SHOT", "studio_shot.png")
                    pathlib.Path(to).write_bytes(base64.b64decode(c["data"]))
                    out.append(f"saved image {to}")
                else:
                    out.append(str(c.get("text", c)))
            return "\n".join(out).strip()
        except (RuntimeError, OSError, ValueError, LookupError):  # the server closed, or Studio is another one now
            if getattr(_mine, "p", None):
                _mine.p.kill()
            _mine.p = None
    return None


def run(code, dm="Edit"):
    out = keep("execute_luau", {"code": code, "datamodel_type": dm}) if os.environ.get("STUDIO_KEEP") != "0" else None
    if out is not None:
        return out
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
        t.write(code)
    out = ""
    for _ in range(3):
        r = subprocess.run([sys.executable, str(LIVE), "execute_luau", "--file", t.name, "code",
                            json.dumps({"datamodel_type": dm})], capture_output=True, text=True, encoding="utf-8")
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        if "StudioMCP closed" not in out:
            break
        time.sleep(5)
    os.unlink(t.name)
    return out


def playing():
    """True while a Play session runs in Studio (the owner's or a tool's)."""
    return "client up" in run("return 'client up'", "Client")


GRAPHICS = "local r = settings().Rendering local was = r.QualityLevel.Name r.QualityLevel = Enum.QualityLevel.%s return '<' .. was .. '>'"
HIS = pathlib.Path(__file__).resolve().parents[1] / "qa" / ".graphics"  # the owner's own graphics level while a clip is filmed


def _graphics(film):
    """2026-12-29: his Studio runs at graphics level 2, where Roblox draws one ViewportFrame a frame: every creature in a menu jerked in the
    clips ("still looks like 4 fps"). A clip is filmed at level 10, a common PC's (STUDIO_FILM_LEVEL=Level21 = a strong one's, for the trailer), where it draws them all; then he gets his level back,
    at the latest when Play stops, also after a tool that broke off (the level waits in a file)."""
    if film:
        was = re.search(r"<(\w+)>", run(GRAPHICS % os.environ.get("STUDIO_FILM_LEVEL", "Level10"), "Client"))
        if was and not HIS.exists():
            HIS.write_text(was[1])
        time.sleep(0.4)
    elif HIS.exists():
        run(GRAPHICS % HIS.read_text(), "Client" if playing() else "Edit")


def call(tool, args):
    if tool == "video_capture" and args.get("datamodel_type") == "Client" and args.get("is_start"):
        _graphics(True)
    if tool == "video_capture" and os.environ.get("STUDIO_WGC"):  # the trailer's clips: a true 60 pictures a second
        import studio_wgc
        out = studio_wgc.start() if args.get("is_start") else studio_wgc.stop()
        if not args.get("is_start"):
            _graphics(False)
        return out
    if tool == "start_stop_play" and args.get("is_start") and not os.environ.get("STUDIO_ALLOW_BUSY"):
        # Day 18: the owner may be playtesting in Studio. A tool that "starts" Play on top of a running session takes
        # over the camera and the profile and then stops the owner's session, so refuse instead.
        # Day 19: the Edit datamodel now answers during Play too, so ask the Client one: it exists only while Play runs
        if playing():
            raise SystemExit("Studio is already in Play mode: someone may be playtesting, so this tool will not start "
                             "(or later stop) Play. Stop that session first, or set STUDIO_ALLOW_BUSY=1.")
    if tool == "start_stop_play" and args.get("is_start"):
        # 2026-12-24: at every full and half hour Boreas comes (docs/FROSTFALL.md), with his film and his sky, in the middle of whatever is being
        # tested. A test starts a quarter of an hour from both visits, whatever the time is; the owner's own Play keeps the real clock.
        run("workspace:SetAttribute('FrostShift', (900 - os.time()) % 1800) return 1", "Edit")
    if tool == "screen_capture" and "datamodel_type" not in args:
        # Day 19: Studio's capture tool now wants the datamodel named: the running game's view in Play, the editor's otherwise
        args = {**args, "datamodel_type": "Client" if playing() else "Edit"}
    out = keep(tool, args) if os.environ.get("STUDIO_KEEP") != "0" else None
    if out is None:
        r = subprocess.run([sys.executable, str(LIVE), tool, json.dumps(args)], capture_output=True, text=True, encoding="utf-8")
        out = ((r.stdout or "") + (r.stderr or "")).strip()
    if tool == "video_capture" and not args.get("is_start"):
        _graphics(False)
    if tool == "start_stop_play" and not args.get("is_start") and HIS.exists():
        run(GRAPHICS % HIS.read_text(), "Edit")
        HIS.unlink()
    if tool == "start_stop_play":
        # Day 5: Studio runs Play at about 15 fps while another window has focus, which doubled every probe's run time
        # and skewed timings. studio_win lifts the cap with a window message (no focus change) and gives it back after.
        try:
            import studio_win
            studio_win.run("wake" if args.get("is_start") else "rest")
        except Exception:
            pass
        if not args.get("is_start"):
            run("workspace:SetAttribute('FrostShift', nil) return 1", "Edit")
    return out


def lstr(s):
    n = next(n for n in range(1, 30) if f"]{'=' * n}]" not in s)
    return f"[{'=' * n}[\n{s}]{'=' * n}]"


def kind(name):
    if name.endswith(".server.luau"): return name[:-12], "Script"
    if name.endswith(".client.luau"): return name[:-12], "LocalScript"
    return name[:-5], "ModuleScript"


HELPER = r'''
local function path(parent, folders)
  local o = game
  for s in string.gmatch(parent, "[^.]+") do o = o:FindFirstChild(s) or game:GetService(s) end
  for _, n in folders do
    local c = o:FindFirstChild(n)
    if not c then c = Instance.new("Folder"); c.Name = n; c.Parent = o end
    o = c
  end
  return o
end
local function put(p, name, cls, src)
  local s = p:FindFirstChild(name)
  if s and s.ClassName ~= cls then s:Destroy(); s = nil end
  if not s then s = Instance.new(cls); s.Name = name; s.Parent = p end
  s.Source = src
  return s
end'''


def studio_hashes():
    """Md5 of every script's source in Studio by full name, so sync sends only what differs (a full send took 55 s)"""
    out = run("""local E, out = game:GetService('EncodingService'), {}
for _, svc in { 'ReplicatedStorage', 'ServerScriptService', 'StarterPlayer', 'ReplicatedFirst', 'ServerStorage' } do
  for _, s in game:GetService(svc):GetDescendants() do
    if s:IsA('LuaSourceContainer') then
      table.insert(out, 'MD5 ' .. (string.gsub(E:ComputeStringHash(s.Source, Enum.HashAlgorithm.Md5), '.', function(c) return string.format('%02x', string.byte(c)) end)) .. ' ' .. s.ClassName .. ' ' .. s:GetFullName())
    end
  end
end
return table.concat(out, '\\n')""")
    return {m[3].strip(): (m[1], m[2]) for m in re.finditer(r"MD5 (\w{32}) (\w+) (.+)", out)}


def sync(filters):
    src = ROOT / "src"
    have, same = studio_hashes(), 0
    batch, size, results = [], 0, []

    def flush():
        nonlocal batch, size
        if batch:
            results.append(run(HELPER + "\nlocal out = {}\n" + "\n".join(batch) + "\nreturn table.concat(out, '\\n')"))
        batch, size = [], 0

    every, chosen = {}, []
    for sub, parent, fname in MAP:
        folder = src / sub
        if not folder.exists():
            continue
        for f in sorted(folder.rglob("*.luau")):
            rel = f.relative_to(folder).parts
            if len(rel) > 1 and rel[0] in SKIP.get(sub, ()):
                continue
            name, cls = kind(rel[-1])
            every[name] = item = (parent, ([fname] if fname else []) + list(rel[:-1]), name, cls, f)
            if not filters or any(x in "/".join((sub,) + rel) for x in filters):
                chosen.append(item)
    # a module Studio has never seen comes along with the script that waits for it, or that script hangs in Play
    known = {k.rsplit(".", 1)[-1] for k in have} | {c[2] for c in chosen}
    for parent, folders, name, cls, f in chosen:  # grows while it runs
        body = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        for n in re.findall(r'WaitForChild\("(\w+)"', body):
            if n in every and n not in known:
                known.add(n)
                chosen.append(every[n])
        if have.get(".".join([parent] + folders + [name])) == (hashlib.md5(body.encode()).hexdigest(), cls):
            same += 1
            continue
        luau_list = "{" + ", ".join(json.dumps(x) for x in folders) + "}"  # Luau table, not a JSON array
        batch.append(f"do local p = path({json.dumps(parent)}, {luau_list})\n"
                     f"local s = put(p, {json.dumps(name)}, {json.dumps(cls)}, {lstr(body)})\n"
                     f"table.insert(out, s:GetFullName() .. ' ' .. #s.Source) end")
        size += len(body)
        if size > 300_000:
            flush()
    flush()
    # the remotes stand in the place itself: made by the server while the first player joins, one in some thousand never reached
    # him, and he sat on the loading screen for good (2026-12-24, "Infinite yield ... PlayerSaluted")
    run("local m = game:GetService('ReplicatedStorage').Shared.Remotes:Clone() require(m).Create() m:Destroy() return 1")
    return "\n".join(results + [f"{same} scripts already the same"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "luau":
        print(run(pathlib.Path(a[1]).read_text(encoding="utf-8"), a[2] if len(a) > 2 else "Edit"))
    elif a[0] == "eval":
        print(run(a[1], a[2] if len(a) > 2 else "Edit"))
    elif a[0] == "sync":
        print(sync(a[1:]))
    elif a[0] == "call":
        print(call(a[1], json.loads(a[2]) if len(a) > 2 else {}))
