"""Coordinator only, Edit mode (Day 6): write each pet's seat height (tools/art/pet_seats.py, "seat_y" in
assets/models/SculptPets/<Id>.json) onto its template in ReplicatedStorage.Assets.Pets as the attribute SeatY, without
inserting the meshes again. tools/stud_pets_swap.py sets the same attribute when it stages a pet.
    python tools/pet_seats_apply.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio

ROOT = pathlib.Path(__file__).resolve().parents[1]
seats = {}
for f in sorted((ROOT / "assets" / "models" / "SculptPets").glob("*.json")):
    j = json.loads(f.read_text(encoding="utf-8"))
    if j.get("seat_y") is not None:
        seats[f.stem] = j["seat_y"]
code = """
local seats = game:GetService("HttpService"):JSONDecode(__MAP__)
local pets = game:GetService("ReplicatedStorage").Assets.Pets
local n, miss = 0, {}
for id, y in seats do
	local m = pets:FindFirstChild(id)
	if m then m:SetAttribute("SeatY", y) n += 1 else table.insert(miss, id) end
end
return string.format("SeatY set on %d templates, missing %d %s", n, #miss, table.concat(miss, ","))
"""
print(studio.run(code.replace("__MAP__", studio.lstr(json.dumps(seats))), "Edit").strip()[-200:])
