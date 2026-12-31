"""The quieter flying areas (src/server/WorldBuilder/Calm.luau), in the open place, Edit mode; behind tools/studio_lock.py.
    python tools/calm_sections.py apply [n ...]     sections n (none = all 16): the whole section goes to ServerStorage.CorridorSpare, a quieter copy takes its place
    python tools/calm_sections.py undo [n ...]      the whole sections come back
Every apply starts from the whole section again. A rebuilt corridor (tools/build_world.py Corridor) is made quiet by itself."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

what, only = sys.argv[1], ", ".join(str(int(a)) for a in sys.argv[2:])
assert what in ("apply", "undo"), __doc__
if studio.playing():
    raise SystemExit("Studio is in Play mode: not now")
print(studio.sync(["WorldBuilder/Calm"]))
print(studio.run(f"""local wb = game:GetService("ServerStorage").WorldBuilder
local m = wb.Calm:Clone() -- (Edit keeps a module it has once required)
m.Parent = wb
local ok, res = pcall(function() return require(m).{what.capitalize()}({'{' + only + '}' if only else 'nil'}) end)
m:Destroy()
return (if ok then "OK\\n" else "FAIL ") .. tostring(res)"""))
