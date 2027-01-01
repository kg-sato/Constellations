"""pet_stand (1 January 2027; the owner: "Alot of the reveals have our pets being extremely rigid and floating on their feet instead of being planted"): every creature as it stands in a film,
on this PC without Studio. The game's own pose code moves it (tools/gait_film.py's engine), its real mesh is measured.
    python tools/pet_stand.py [Id ...] [all] [rev=<git revision>]
Twelve seconds of a reveal: it looks at him, looks up at the number, perks, leans, rubs its nose, hops and stands. For every foot the gap between its lowest point and the ground, in studs, while it
stands: the worst of them in the middle of each act, and for how much of the time each foot is up. Then how many degrees head, ears, jaw, tail, wings and trunk turn within a second and a half.
LOOK AT = a foot over 0.15 studs off the ground or in it for more than a third of an act, or a creature that hardly moves. all = every line. Exit code 1 when there is one."""
import json
import pathlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import creature_bones as C  # noqa: E402
import film_scan as F  # noqa: E402
import gait_film as G  # noqa: E402

ACTS = [("look", 0.6, 3), ("number", 3.3, 5), ("perk", 5.3, 6.4), ("lean", 6.7, 7.9), ("nuzzle", 8.2, 9.4), ("stand", 10.4, 12)]
SIM = G.RUN + r"""
local n = function(x) return string.format("%.4g", x) end
for _, c in LIST do
	local rig = rigOf(c[1], c[2], c[3])
	rig.open = true
	local a = rig.gait
	local hover = a.home == "hover" or #a.limbs == 0 and a.home ~= "ground"
	print("K", c[1], a.home, #a.limbs, a.air)
	a.look, a.film = true, true
	local dt, did = 1 / 60, {}
	local function once(t, at, pose, secs)
		if t >= at and not did[at] then did[at] = true PetGait.Pose(a, pose, secs) end
	end
	for f = 1, 720 do
		local t = f * dt
		CLOCK = t
		a.lookY, a.lookP = if t < 3 then 1 elseif t < 5 then -0.7 else 0.5, if t < 3 then -0.1 elseif t < 5 then 0.45 else 0
		once(t, 5, "perk", 0.4) once(t, 6.5, "lean", 0.4) once(t, 8, "nuzzle", 0.4) once(t, 9.5, "hop", 1.4) once(t, 9.6, "stand", 0.3)
		a.ds, a.dyaw, a.fast, a.air = 0, 0, false, if hover then 1 else 0
		table.clear(moveParts) table.clear(moveCFs)
		poseRig(rig, CFrame.new(), PetGait.Step(a, dt, t, nil))
		if f % 6 == 0 then
			local row = { "F", c[1] }
			for i in rig.parts do
				local d = moveCFs[i] * rig.offsets[i]:Inverse()
				table.insert(row, table.concat({ n(d.p.X), n(d.p.Y), n(d.p.Z), n(d.r[1]), n(d.r[2]), n(d.r[3]), n(d.r[4]), n(d.r[5]), n(d.r[6]), n(d.r[7]), n(d.r[8]), n(d.r[9]) }, ","))
			end
			print(table.concat(row, " "))
		end
	end
end"""


def skin(pid):
    """{part: its corners as the model stands, studs of the game}"""
    d = json.loads((C.look() / f"{pid}.json").read_text(encoding="utf-8"))
    j, b = C.read(C.look() / f"{pid}.glb")
    k, out = d["game_height"] / d["height"], {}
    for n in j["nodes"]:
        if "mesh" in n and not n["name"].startswith("Grey_"):
            v = np.concatenate([C.get(j, b, q["attributes"]["POSITION"]) for q in j["meshes"][n["mesh"]]["primitives"]]) + np.array(n.get("translation", (0, 0, 0)))
            out[n["name"]] = v * (-k, k, -k)
    return out, d["game_height"]


def one(pid, rev=None):
    row, names = G.creature(pid)
    said = G.luau(G.engine(rev) + "local LIST = {" + row + "}\n" + SIM).splitlines()
    _, _, home, limbs, _ = said[0].split()
    v, high = skin(pid)
    frames = [[np.array([float(x) for x in q.split(",")]) for q in s.split()[2:]] for s in said[1:]]
    feet = {}
    for nm in names:
        m = re.match(r"(?:Leg|Shin)([FHMN]?[LR])$", nm)
        if m and nm in v:
            feet.setdefault(m[1], []).append(names.index(nm))
    low = {k: min(v[names[p]][:, 1].min() for p in at) for k, at in feet.items()}
    for k in list(feet):  # the forepaws of one that sits up hang
        if min(y for q, y in low.items() if (q[0] == "F") == (k[0] == "F")) > .05 * high:
            del feet[k]
    gaps = {k: [] for k in feet}
    rows = {"high": high, "pose": []}
    trunk = names.index("Body") if "Body" in names else 0
    for i, fr in enumerate(frames):
        for k, at in feet.items():
            gaps[k].append(min(float((v[names[p]] @ fr[p][3:].reshape(3, 3).T)[:, 1].min() + fr[p][1]) for p in at))
        R = fr[trunk][3:].reshape(3, 3)
        rows["pose"].append((0.1 * (i + 1), {names[p]: R.T @ q[3:].reshape(3, 3) for p, q in enumerate(fr) if p != trunk}, R, fr[trunk][:3]))
    most, out, bad = .15, [], False
    for act, a, b in ACTS:
        s = slice(int(a * 10), int(b * 10))
        g = {k: np.array(x[s]) for k, x in gaps.items()}
        if not g or home == "hover":
            break
        worst = max(g, key=lambda k: abs(np.median(g[k])))
        m = float(np.median(g[worst]))
        up = {k: float((np.abs(x) > most).mean()) for k, x in g.items()}
        bad |= max(up.values()) > .34
        out.append(f"{act} {worst} {m:+.2f}{'!' if max(up.values()) > .34 else ''}")
    live = F.moves({**rows, "pose": rows["pose"][5:50]})
    stiff = live.get("head", 9) < 5 and live.get("body", 9) < 2.5
    return bad or stiff, f"{pid:20} {home:6} {limbs}  {'  '.join(out):110} {' '.join(f'{k} {x:.1f}' for k, x in live.items())}{'  STIFF' if stiff else ''}"


def main():
    args = sys.argv[1:]
    opt = dict(a.split("=", 1) for a in args if "=" in a)
    pets = [a for a in args if "=" not in a and a != "all"] or sorted(p.stem for p in C.look().glob("*.json") if "parts" in json.loads(p.read_text(encoding="utf-8")) and not p.stem.startswith("WinterEgg"))
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda p: one(p, opt.get("rev")), pets))
    for bad, line in got:
        if bad or "all" in args or len(pets) < 9:
            print("LOOK AT" if bad else "ok     ", line)
    n = sum(b for b, _ in got)
    print(len(got) - n, "of", len(got), "stand on their feet and live")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
