"""pet_seats (Day 6): where a rider stands on each pet. Headless Blender; reads the built pets back from
assets/models/SculptPets and writes "seat_y" (studs over the pet's bottom, at scale 1) into each <Id>.json.

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/pet_seats.py -- [Id ...]

Why: in the reveal the rarest pet catches the player, who lands on it. The cutscene used the top of the pet's whole
box, which is fine for a brick mascot but puts the rider in the air over a real animal: at the wing tips of a dragon,
the halo of a wolf, the crown of a lion. The seat is the highest level of the Body part, over the middle of the back,
where the body is still at least a third of its width across (so not a fin, a spine or a saddle horn). An upright
creature (head over the body: owl, hamster) is stood on its head instead, measured the same way. SEAT overrides one by
hand (design decision, in studs at scale 1)."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studlib as S

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "SculptPets")
SEAT = {"CloudSlime": 2.9, "SaucerSquid": 7.1}  # SaucerSquid: on the glass dome, not inside the saucer disc  # the drop narrows to a tip: stand near the tip, not inside the cone


def polys(o):
    """world-space vertex lists of the object's faces (merged faces are large, so sample faces, not vertices)"""
    M = o.matrix_world
    return [[M @ o.data.vertices[i].co for i in f.vertices] for f in o.data.polygons]


def broad_top(faces, cy, ry, need):
    """highest level at which the faces crossing the band |y - cy| <= ry are together at least `need` wide: the top of
    a back or a head, not of a fin, spine, horn or ear standing on it"""
    band = [f for f in faces if min(v.y for v in f) <= cy + ry and max(v.y for v in f) >= cy - ry]
    levels = sorted({round(v.z, 3) for f in band for v in f}, reverse=True)
    for L in levels:
        xs = [v.x for f in band for v in f if v.z >= L - 1e-4]
        if xs and max(xs) - min(xs) >= need:
            return L
    return None


def seat(pid):
    S.new_scene()
    root, obs, data = S.import_pet(OUT, pid)
    bpy.context.view_layer.update()
    by = {o.name.split(".")[0]: o for o in obs}
    B = polys(by["Body"])
    bx = [v.x for f in B for v in f]
    bl = [v.y for f in B for v in f]
    cy = (min(bl) + max(bl)) / 2
    w, ln = max(bx) - min(bx), max(bl) - min(bl)
    top = broad_top(B, cy, max(0.15 * ln, 0.15), 0.35 * w)
    how = "back"
    if "Head" in by:
        H = polys(by["Head"])
        hx = [v.x for f in H for v in f]
        hy = [v.y for f in H for v in f]
        hcy = (min(hy) + max(hy)) / 2
        if abs(hcy - cy) < 0.3 * ln:  # the head sits over the body: stand on the head
            t2 = broad_top(H, hcy, max(0.25 * (max(hy) - min(hy)), 0.12), 0.35 * (max(hx) - min(hx)))
            if t2 is not None and (top is None or t2 > top):
                top, how = t2, "head"
    if top is None:
        top, how = data["height"], "box"
    if pid in SEAT:
        top, how = SEAT[pid], "set by hand"
    data["seat_y"] = round(top, 3)
    with open(os.path.join(OUT, pid + ".json"), "w") as f:
        json.dump(data, f, indent=1)
    print("SEAT %-17s %5.2f of height %5.2f (%s)" % (pid, top, data["height"], how))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or sorted(f[:-5] for f in os.listdir(OUT) if f.endswith(".json"))
    for pid in ids:
        seat(pid)


if __name__ == "__main__":
    main()
