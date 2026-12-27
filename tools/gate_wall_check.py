"""Does a section show its neighbour only through the gate? (owner, 2026-12-26). Reads the corridor as it stands in the open place
(Edit, it changes nothing), rebuilds it in Blender with the real models of the walls, floors, gates and gate walls and a plain box
for every other part, and looks along the corridor from 25 points of the flight window before each of the 15 gates (60 to 900 studs,
the middle and the four corners). About a minute.
    python tools/studio_lock.py --side <name> -- python tools/gate_wall_check.py [gate ...] [again]     (again = with the last reading)
PASS = nothing of the next sections shows beside or under the gate, nor over it below the tops of the side walls; the gate wall
leaves the gate's opening and the flight window free. What shows is looked at again from a third of a stud away: a real gap is still
there, the hair-line where two faces of a model meet is not. A FAIL paints what it saw into qa/gates1227/leak_<gate>.png:
red = what shows of the next sections, blue = the gate wall, grey = the section itself."""
import json, math, pathlib, re, subprocess, sys  # noqa: E401

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "gates1227"
BLENDER = pathlib.Path.home() / "Documents" / "Scheduler" / "build" / "tools" / "blender-4.3.2-windows-x64" / "blender.exe"
READ = """
local sky, o = workspace.SkyCorridor, {}
local function add(root, zone, kind)
	for _, d in root:GetDescendants() do
		if d:IsA('BasePart') and d.Transparency < 1 then
			local k = kind or (d:FindFirstAncestor('SectionWalls') and 'wall') or (d:FindFirstAncestor('SectionFloor') and 'floor') or 'box'
			local n = {}
			for i, v in { d.CFrame:GetComponents() } do n[i] = math.round(v * 1e6) / 1e6 end -- (three figures would open the seams between two parts of a wall)
			for i, v in { d.Size.X, d.Size.Y, d.Size.Z } do n[12 + i] = math.round(v * 100) / 100 end
			table.insert(o, { zone, k, d.Name, n })
		end
	end
end
local z = __Z__
add(sky.FloatingDecor['Zone_' .. z], z)
if z > 1 then add(sky.SectionGates['Gate_' .. z], z, 'gate') end
for _, m in sky.StormClouds:GetChildren() do if m:GetAttribute('ZoneId') == z then add(m, z, 'box') end end
local from = __FROM__ -- (a reading over 100,000 letters is cut off)
return game:GetService('HttpService'):JSONEncode({ table.unpack(o, from, math.min(#o, from + 299)) })"""


def read():
    import studio
    from section_walls_swap import HOME, INFO, last_id
    t = studio.run("local o = {} for _, m in workspace.SkyCorridor.FloatingDecor:GetDescendants() do if m:IsA('Model') and m:GetAttribute('AssetId') "
                   "then o[m.Name] = m:GetAttribute('AssetId') .. ' ' .. m:GetAttribute('Tris') end end return game:GetService('HttpService'):JSONEncode(o)", "Edit")
    there = json.loads(t[t.index("{"):t.rindex("}") + 1])
    old = [n for n, d in HOME.items() if d.name == "GateWalls" and there.get(n) != "%s %d" % (last_id(d / (n + ".glb")), sum(INFO[n]["tris"].values()))]
    if old:  # the shapes come from the files, so a wall that was not installed would pass unseen
        sys.exit("FAIL the place does not hold the newest " + ", ".join(old) + ": tools/section_walls_swap.py, then build_world.py Corridor")
    parts = []
    for z in range(1, 17):
        page, n = [0], 1
        while page:
            t = studio.run(READ.replace("__Z__", str(z)).replace("__FROM__", str(n)), "Edit")
            page = json.loads(t[t.index("["):t.rindex("]") + 1])
            parts, n = parts + page, n + 300
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts.json").write_text(json.dumps(parts))
    print(len(parts), "parts read")


def look(gates):
    """in Blender"""
    sys.path.insert(0, str(ROOT / "tools" / "art"))
    import bpy
    import gate_walls as G
    import numpy as np
    from mathutils import Matrix
    W, H = 384, 180
    half = [int(re.search(k + r" = (\d+)", (ROOT / "src/shared/CorridorMath.luau").read_text(encoding="utf-8"))[1]) for k in ("HALF_WIDTH", "HALF_HEIGHT")]
    parts, S = json.loads((OUT / "parts.json").read_text()), G.W
    sc = S.new_scene()
    sc.view_settings.view_transform, sc.eevee.taa_render_samples, sc.render.filter_size = "Raw", 1, 0
    sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "32"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    m = bpy.data.materials.new("flat")  # every object in its own flat colour, its back unseen as in the game
    m.use_nodes = m.use_backface_culling = True
    t = m.node_tree
    t.nodes.clear()
    e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(t.nodes.new("ShaderNodeObjectInfo").outputs["Color"], e.inputs[0])
    t.links.new(e.outputs[0], o.inputs[0])
    home = {p.stem: p for d in ("SectionWalls", "GateWalls", "Vox/corridor") for p in (ROOT / "assets" / "models" / d).glob("*.glb")}
    meshes, objs, tops = {}, [], {}

    def mesh(name):
        """a part's own mesh, its box 1 x 1 x 1 round 0, in Blender's axes of the file"""
        stem = next(q for q in (name, name[:-4], name[:-1]) if q in home)
        for ob in S._load(str(home[stem])):
            v = np.array([tuple(ob.matrix_world @ p.co) for p in ob.data.vertices])
            lo, hi = v.min(0), v.max(0)
            ob.data.transform(Matrix.Diagonal((*(1 / (hi - lo)), 1)) @ Matrix.Translation(-(lo + hi) / 2) @ ob.matrix_world)
            ob.data.materials.clear()
            ob.data.materials.append(m)
            meshes[ob.name.split(".")[0]] = ob.data
            bpy.data.objects.remove(ob)
    boxes = {}
    for zone, kind, name, n in parts:
        M = Matrix(((*n[3:6], n[0]), (*n[6:9], n[1]), (*n[9:12], n[2]), (0, 0, 0, 1)))
        if kind == "box":
            boxes.setdefault(zone, []).append(np.array([tuple(S.TO_BLENDER @ M @ S.Vector((x * n[12] / 2, y * n[13] / 2, q * n[14] / 2))) for x in (-1, 1) for y in (-1, 1) for q in (-1, 1)]))
            continue
        if name not in meshes:
            mesh(name)
        ob = bpy.data.objects.new(name, meshes[name])
        ob.matrix_world = S.TO_BLENDER @ M @ Matrix.Diagonal((*n[12:15], 1)) @ S.FROM_FILE
        sc.collection.objects.link(ob)
        objs.append((ob, zone, "gatewall" if name.startswith("GateWall") else kind))
        if kind == "wall" and not name.startswith("GateWall") and not name.endswith("Glow"):
            tops.setdefault((zone, n[0] > 0), []).append(M @ S.Vector((0, n[13] / 2, 0)))
    side = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    for zone, b in boxes.items():
        me = bpy.data.meshes.new("boxes")
        me.from_pydata(np.concatenate(b).tolist(), [], np.concatenate([side + 8 * i for i in range(len(b))]).tolist())
        me.materials.append(m)
        ob = bpy.data.objects.new("boxes", me)
        sc.collection.objects.link(ob)
        objs.append((ob, zone, "box"))
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.angle, cd.clip_start, cd.clip_end = "VERTICAL", math.radians(86), 1, 6000
    cam = sc.camera = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    ty = math.tan(math.radians(43)) * ((np.arange(H) + .5) / H * 2 - 1)[:, None]  # a pixel's way up and to the right, one stud ahead
    tx = math.tan(math.radians(43)) * W / H * ((np.arange(W) + .5) / W * 2 - 1)[None]
    bad = 0
    for z in gates:
        own, start, hole = S.spans()[z - 2][0], S.spans()[z - 1][0], G.outline(z)[1]
        for ob, zone, kind in objs:
            ob.hide_render = not z - 2 <= zone <= z + 3 or kind == "box" and zone < z  # (a ring round the route would be a shut door as a box)
            ob.color = (0, 0, 1, 1) if kind == "gatewall" and zone == z - 1 else (.2, .2, .2, 1) if zone < z or zone == z and kind == "gate" else (1, 0, 0, 1)
        def grow(q, n):
            for _ in range(n):
                g = q.copy()
                g[1:] |= q[:-1]
                g[:-1] |= q[1:]
                g[:, 1:] |= q[:, :-1]
                g[:, :-1] |= q[:, 1:]
                q = g
            return q
        grown, inner = grow(hole, 6), ~grow(~hole, 12)  # studs: the thickness of the gate and of its wall, seen at a slant
        # the tops of the side walls where they meet the gate: the lower of both sides
        ends = [max(((p - S.at(start)).dot(S.ABOVE) for p in tops.get((z - 1, right), []) if (p - S.at(start)).dot(S.ALONG) > -300), default=9e9) for right in (False, True)]
        near = 9e9  # studs from the flight window's edge to the nearest corner of the gate wall
        for ob, zone, kind in objs:
            if kind == "gatewall" and zone == z - 1:
                v = [S.TO_BLENDER.inverted() @ ob.matrix_world @ p.co - S.at(start) for p in ob.data.vertices]
                near = min(near, min(max(abs(p.x) - half[0], abs(p.dot(S.ABOVE)) - half[1]) for p in v))

        def view(back, x, y):
            eye = S.at(start - back, x, y)
            cam.matrix_world = S.TO_BLENDER @ S.look_at(eye, eye + S.ALONG, S.ABOVE)
            sc.render.filepath = str(OUT / "check.tmp.exr")
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(sc.render.filepath)
            a = S.pixels(im)[..., :3]
            bpy.data.images.remove(im)
            px, py = x + back * tx, y + back * ty  # where a pixel's ray goes through the gate's plane
            gx, gy = np.broadcast_arrays(np.floor(px + 200).astype(int), np.floor(py + 200).astype(int))
            there = (gx >= 0) & (gx < 400) & (gy >= 0) & (gy < 400)
            at = lambda q: there & q[gy.clip(0, 399), gx.clip(0, 399)]  # noqa: E731
            red, blue = a[..., 0] > .6, (a[..., 2] > .6) & (a[..., 0] < .4)
            return a, px, np.broadcast_to(py, red.shape), red & ~at(grown), (blue & at(inner)).sum(), (red & at(hole)).sum()
        seen, worst, over, shut, through = 0, None, 9e9, 0, 0
        for back in (60, 150, 300, 600, 900):
            back = min(back, start - own - 5)
            for x, y in ((0, 0), (-95, -38), (95, -38), (-95, 38), (95, 38)):
                a, px, py, out, wall, next_ = view(back, x, y)
                if out.any():
                    out &= grow(view(back, x + .3, y + .2)[3], 2)
                if (out & (py > 60)).any():
                    over = min(over, py[out & (py > 60)].min())
                leak = out & (py < min(ends))
                shut += wall if back > 100 and x == 0 else 0
                through += next_
                if leak.sum() > seen:
                    seen, worst = leak.sum(), (back, x, y, round(px[0, np.nonzero(leak)[1]].mean()), round(py[leak].mean()), a.copy())
        (OUT / "check.tmp.exr").unlink()
        fail = seen > 0 or shut > 0 or through == 0 or near < 0
        bad += fail
        print(("FAIL" if fail else "PASS"), "gate", z, "| shows beside, under or low over the gate:", seen, "pixels" + (" from %d studs, %d, %d at %d, %d" % worst[:5] if worst else ""),
              "| over the wall from %s studs up, side walls %d" % ("nothing" if over > 9e8 else round(over), min(ends)), "| in the opening: next section", through, "gate wall", shut, "| flight window free by %.0f studs" % near, flush=True)
        if worst:
            S.write_png(np.repeat(np.repeat(worst[5], 3, 0), 3, 1), str(OUT / ("leak_%d.png" % z)))
    print("SUMMARY", bad, "of", len(gates), "gates fail")
    return bad


if __name__ == "__main__":
    if "--" in sys.argv:
        sys.exit(look([int(a) for a in sys.argv[sys.argv.index("--") + 1:]]) > 0)
    args = sys.argv[1:]
    if "again" not in args:
        read()
    r = subprocess.run([str(BLENDER), "-b", "--factory-startup", "-t", "4", "--python-exit-code", "1", "-P", __file__, "--", *([a for a in args if a.isdigit()] or map(str, range(2, 17)))],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    keep = [s for s in r.stdout.splitlines() if s.startswith(("PASS", "FAIL", "SUMMARY"))]
    print("\n".join(keep) or r.stdout[-1500:] + r.stderr[-3000:])
    sys.exit(r.returncode)
