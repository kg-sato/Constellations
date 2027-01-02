"""Static top-down spatial validator and blueprint renderer for the Constellation Hub.

Parses WorldConfig.luau, Hub.luau, Plots.luau and Corridor.luau without needing Roblox Studio, checks the launch lane,
pinch gaps, every pen's walk and line of sight to the launch pad, station reach, bounds, training spots and prop
collision flags, and writes a labeled top-down plan to qa/hub_blueprint.png.

Day 19 (second pass): the pens stand on a half ring round the launch pad, each turned to face it
(WorldConfig.PenRing), and the stations stand beside the pad (WorldConfig.StationCFrame), so every shape here is a
turned rectangle (a convex polygon), not an axis-aligned one.

  python tools/hub_layout_check.py [--warn-only]
"""
from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORLD_CONFIG = ROOT / "src" / "shared" / "Config" / "WorldConfig.luau"
HUB_LUAU = ROOT / "src" / "server" / "WorldBuilder" / "Hub.luau"
PLOTS_LUAU = ROOT / "src" / "server" / "WorldBuilder" / "Plots.luau"
CORRIDOR_LUAU = ROOT / "src" / "server" / "WorldBuilder" / "Corridor.luau"
OUT_PNG = ROOT / "qa" / "hub_blueprint.png"

LANE_HALF = 20.0           # the launch lane between the spawn and the pad: |x| under this stays empty
PINCH = (0.5, 10.0)        # a gap between two solids, or between a solid and a walk, must not fall inside this
SPOKE_W, RUNWAY_W = 5.0, 12.0
# HubLaunchPad's two wing feet (tools/art/hub_pad.py): |x| range, and how far north of the pad's centre they stand
PAD_WING_FOOT = (14.5, 20.5, 4.5, 11.5)
GATE_COLUMN = (74.0, 6.53)  # Gate_1's column plinths (Corridor.luau gate1): |x| of each centre, and the corner reach of
                            # the RomanColumn's 9.23-stud square plinth, which Corridor turns 45 degrees (Day 23: was a 9 x 9 box)
STATIONS = ("WingShop", "DailyChest", "SkyTree", "FrostStall", "Airship")  # WorldConfig.Hub points with a stand (from the third on only if they are there)
# Stations of a later section: the seconds they may be away. They need not be in the first view, and CHECK 2 keeps no 10 studs free beside a
# walk to them: the way into the north-east corner, between pen 8 and Gate_1's column, is 15.1 wide. CHECK 3 wants a clear straight way from the spawn
LATER = {"Airship": 6.0}
STATION_LOOK = {"WingShop": ((64, 150, 255), "WING SHOP"), "DailyChest": ((255, 96, 170), "DAILY GIFT"), "SkyTree": ((120, 214, 90), "SKY TREE"), "FrostStall": ((150, 220, 255), "FROSTFALL"), "Airship": ((255, 176, 72), "AIRSHIP")}
SIGN = (4.0, -0.95, 0.7)     # the pen's sign and the training gate's foot (tools/art/hub_portal.py): half width, front, back
RIG = (5.95, -3.4, 2.9)
FLUSH = PINCH[0]           # two stations this close (or closer) stand side by side as one row
ACCENT = [(255, 95, 95), (255, 165, 60), (255, 215, 60), (120, 220, 90), (70, 190, 255), (125, 125, 255), (200, 110, 255), (255, 120, 200)]

Pt = tuple[float, float]
Poly = list[Pt]


# --------------------------------------------------------------------------------------------- geometry (x, z)

def sub(a: Pt, b: Pt) -> Pt:
    return a[0] - b[0], a[1] - b[1]


def seg_point(p: Pt, a: Pt, b: Pt) -> tuple[float, Pt]:
    """distance from p to the segment a-b, and the nearest point on it"""
    d = sub(b, a)
    L = d[0] * d[0] + d[1] * d[1]
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / L))
    q = (a[0] + t * d[0], a[1] + t * d[1])
    return math.hypot(p[0] - q[0], p[1] - q[1]), q


def cross(o: Pt, a: Pt, b: Pt) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def segs_cross(p: Pt, q: Pt, a: Pt, b: Pt) -> bool:
    return cross(p, q, a) * cross(p, q, b) < 0 and cross(a, b, p) * cross(a, b, q) < 0


def inside(p: Pt, poly: Poly) -> bool:
    s = [cross(poly[i], poly[(i + 1) % len(poly)], p) for i in range(len(poly))]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)


def seg_poly(a: Pt, b: Pt, poly: Poly) -> tuple[float, Pt]:
    """distance from the segment a-b to a convex polygon (0 when they touch or cross) and the middle of that gap"""
    edges = [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
    if inside(a, poly) or inside(b, poly) or any(segs_cross(a, b, c, d) for c, d in edges):
        return 0.0, a
    best, mid = math.inf, a
    for c, d in edges:
        for p, (s0, s1) in ((a, (c, d)), (b, (c, d)), (c, (a, b)), (d, (a, b))):
            dist, q = seg_point(p, s0, s1)
            if dist < best:
                best, mid = dist, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    return best, mid


def poly_gap(a: Poly, b: Poly) -> tuple[float, Pt]:
    """smallest distance between two convex polygons (0 when they touch or overlap) and the middle of that gap"""
    return min((seg_poly(a[i], a[(i + 1) % len(a)], b) for i in range(len(a))), key=lambda t: t[0])


def turned_rect(origin: Pt, look: Pt, half_w: float, front: float, back: float) -> Poly:
    """a rectangle in a CFrame.lookAt frame: `front` and `back` are local Z (negative = toward `look`)"""
    right = (-look[1], look[0])
    return [(origin[0] + right[0] * u - look[0] * v, origin[1] + right[1] * u - look[1] * v)
            for u, v in ((-half_w, front), (half_w, front), (half_w, back), (-half_w, back))]


def box(x0: float, z0: float, x1: float, z1: float) -> Poly:
    x0, x1 = min(x0, x1), max(x0, x1)
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# --------------------------------------------------------------------------------------------- the world

def num(text: str, key: str) -> float:
    m = re.search(rf"\b{re.escape(key)}\s*=\s*(-?[\d.]+)", text)
    if not m:
        raise ValueError(f"could not find number {key}")
    return float(m.group(1))


def vec3(text: str, key: str) -> tuple[float, float, float]:
    m = re.search(rf"\b{re.escape(key)}\s*=\s*(?:CFrame\.lookAt\(\s*)?Vector3\.new\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)", text)
    if not m:
        raise ValueError(f"could not find Vector3 {key}")
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def table(text: str, name: str) -> dict[str, float]:
    m = re.search(rf"\b{re.escape(name)}\s*(?::\s*\w+\s*)?=\s*\{{([^}}]*)\}}", text)  # an optional Luau type: local STAND: Foot = {...}
    if not m:
        raise ValueError(f"could not find table {name}")
    return {k: float(v) for k, v in re.findall(r"(\w+)\s*=\s*(-?[\d.]+)", m.group(1))}


def parse_world(swap: tuple[str, str] | None = None) -> dict:
    """swap: (regex, replacement) applied to WorldConfig's text first (the self-test's bad layouts)"""
    wc = WORLD_CONFIG.read_text(encoding="utf-8")
    if swap:
        wc, n = re.subn(swap[0], swap[1], wc)
        assert n >= 1, swap
    hub_txt = HUB_LUAU.read_text(encoding="utf-8")
    fc, fs = vec3(wc, "FloorCenter"), vec3(wc, "FloorSize")
    w: dict = {
        "floor": (fc[0] - fs[0] / 2, fc[2] - fs[2] / 2, fc[0] + fs[0] / 2, fc[2] + fs[2] / 2),
        "spawn": vec3(wc, "Spawn")[::2], "pad": vec3(wc, "LaunchPad")[::2], "pad_r": num(wc, "LaunchPadRadius"),
        "walk_speed": num(wc, "WalkSpeed"), "station_r": num(wc, "StationRadius"), "turn": num(wc, "StationTurn"),
        "plot": vec3(wc, "PLOT_SIZE")[0], "ring": table(wc, "WorldConfig.PenRing"), "gate": table(wc, "WorldConfig.Pen")["Gate"],
        "return_point": vec3(wc, "WorldConfig.ReturnPoint")[::2], "stand": table(hub_txt, "local STAND"),
        "train_spot": vec3(wc, "Spot")[::2], "train_rig": vec3(wc, "Rig")[::2], "train_ring": num(wc, "Ring"),
        "sign": vec3(wc, "WorldConfig.PenSign = { At")[::2], "sign_turn": math.radians(num(wc, "Turn")),
        "gate_inset": num(CORRIDOR_LUAU.read_text(encoding="utf-8"), "GATE1_EDGE_INSET"),
        "back_wall": bool(re.search(r'Name\s*=\s*"BackWall"', hub_txt)),
    }
    pad, half = w["pad"], w["plot"] / 2
    pens = []
    for k in range(4):
        for j, side in ((1, -1), (2, 1)):  # WorldConfig.Plots: odd = west, even = east, nearest the spawn line first
            a = math.radians(side * (k + 0.5) * w["ring"]["Pitch"])
            out = (math.sin(a), math.cos(a))
            c = (pad[0] + out[0] * w["ring"]["Radius"], pad[1] + out[1] * w["ring"]["Radius"])
            face = (-out[0], -out[1])
            right = (-face[1], face[0])

            def local(u: float, v: float, c=c, face=face, right=right) -> Pt:  # plot-local (X, Z) to the world
                return c[0] + right[0] * u - face[0] * v, c[1] + right[1] * u - face[1] * v

            t = w["sign_turn"]
            ahead, at = local(w["sign"][0] - math.sin(t), w["sign"][1] - math.cos(t)), local(*w["sign"])
            pens.append({"sign": turned_rect(at, sub(ahead, at), *SIGN), "rig_poly": turned_rect(local(*w["train_rig"]), face, *RIG), "index": 2 * k + j, "c": c, "face": face, "poly": turned_rect(c, face, half, -half, half),
                         "gate": local(0, -half), "spot": local(*w["train_spot"]), "rig": local(*w["train_rig"])})
    w["pens"] = sorted(pens, key=lambda p: p["index"])
    stations = []
    # Day 23: a stand may have its own footprint (Hub.luau `local TREE`, GIFT, FROST)
    foot = {name: table(hub_txt, f"local {own}") for name, own in (("SkyTree", "TREE"), ("DailyChest", "GIFT"), ("FrostStall", "FROST"), ("Airship", "PIER")) if re.search(rf"\blocal {own}\b", hub_txt)}
    for name in STATIONS:
        if name not in ("WingShop", "DailyChest") and not re.search(rf"\b{name}\s*=\s*Vector3", wc):
            continue
        p = vec3(wc, name)[::2]
        t = math.radians(w["turn"])
        look = (-math.copysign(1, p[0]) * math.sin(t), math.cos(t))
        st = foot.get(name, w["stand"])
        stations.append({"name": name, "p": p, "look": look, "poly": turned_rect(p, look, st["HalfW"], st["Front"], st["Back"]),
                         "front": (p[0] - look[0] * st["Front"], p[1] - look[1] * st["Front"])})
    w["stations"] = stations
    b = table(hub_txt, "local BOARD")  # the boards of the week, beyond the north rim
    p = vec3(wc, "Leaderboard")[::2]
    t = math.radians(w["turn"])
    look = (-math.copysign(1, p[0]) * math.sin(t), math.cos(t))
    w["board"] = {**b, "p": p, "look": look, "poly": turned_rect(p, look, b["HalfW"], b["Front"], b["Back"]), "rows": turned_rect(p, look, b["Pitch"] + b["W"] / 2, 0, 1)}
    signs = re.findall(r"local (\w+): Foot = \{([^}]*)\}", hub_txt)
    w["sign_top"] = {n: float((re.search(r"SignY = ([\d.]+)", v) or [0, "12.4"])[1]) + 2 for n, v in signs}  # a stand's name: its middle, and 4 high
    x0, z0, x1, z1 = w["floor"]
    seal = w["ring"]["Radius"] + half + 6  # Hub.luau: the island's hills start this far from the pad
    w["seal"] = seal
    w["side_end"] = pad[1] + math.sqrt(max(seal ** 2 - x1 ** 2, 0)) + 3
    w["south_half"] = math.sqrt(max(seal ** 2 - (z1 - pad[1]) ** 2, 0)) + 3
    gz = z0 + w["gate_inset"]
    solids = [{"name": f"Plot_{p['index']}", "kind": "pen", "poly": p["poly"]} for p in w["pens"]]
    solids += [{"name": s["name"], "kind": "station", "poly": s["poly"]} for s in stations]
    for sx, tag in ((1, "E"), (-1, "W")):
        a, b, n0, n1 = PAD_WING_FOOT
        solids.append({"name": f"PadWing_{tag}", "kind": "pad", "poly": box(pad[0] + sx * a, pad[1] - n1, pad[0] + sx * b, pad[1] - n0)})
        cx, h = sx * GATE_COLUMN[0], GATE_COLUMN[1]
        solids.append({"name": f"GateColumn_{tag}", "kind": "gate", "poly": [(cx, gz - h), (cx + h, gz), (cx, gz + h), (cx - h, gz)]})
        solids.append({"name": f"Rim_{tag}", "kind": "rim", "poly": box(sx * (x1 - 1.7), z0 - 0.3, sx * (x1 + 0.3), w["side_end"])})
    solids.append({"name": "Rim_N", "kind": "rim", "poly": box(x0, z0 - 0.3, x1, z0 + 1.7)})
    solids.append({"name": "Rim_S", "kind": "rim", "poly": box(-w["south_half"], z1 - 1.7, w["south_half"], z1 + 0.3)})
    w["solids"] = solids

    def rim(to: Pt) -> Pt:  # where a walk from the pad's centre toward `to` leaves the pad
        d = math.hypot(*sub(to, pad))
        return pad[0] + (to[0] - pad[0]) / d * (w["pad_r"] - 0.5), pad[1] + (to[1] - pad[1]) / d * (w["pad_r"] - 0.5)

    # walks: (name, from, to, width): a spoke from the pad to each gate, a walk to each stand, and the runway
    w["walks"] = [(f"Plot_{p['index']}", rim(p["gate"]), p["gate"], SPOKE_W) for p in w["pens"]]
    w["walks"] += [(s["name"], rim(s["front"]), s["front"], 8.0) for s in stations if s["name"] not in LATER]
    w["runway"] = ("Runway", (pad[0], w["spawn"][1] + 4.5), (pad[0], pad[1] + w["pad_r"] - 0.5), RUNWAY_W)
    # where a player can get to: the plaza inside the ring, and the strip north of the two end pens
    inner = math.hypot(w["ring"]["Radius"] - half, half) + 1
    north = max(q[1] for p in w["pens"][-2:] for q in p["poly"] if math.hypot(*sub(q, pad)) > w["ring"]["Radius"]) + 1
    w["reachable"] = lambda q: x0 <= q[0] <= x1 and z0 <= q[1] <= z1 and (math.hypot(*sub(q, pad)) <= inner or q[1] <= north)
    return w


# --------------------------------------------------------------------------------------------- the checks

def evaluate_layout(w: dict) -> tuple[list[tuple[str, str, str]], list[dict]]:
    results: list[tuple[str, str, str]] = []
    markers: list[dict] = []
    pad, spawn, speed = w["pad"], w["spawn"], w["walk_speed"]
    solids = w["solids"]

    # CHECK 1: the launch lane from the spawn past the pad to the gate (the pad's own wings flank the flight line)
    lane = box(-LANE_HALF, w["floor"][1] + 2, LANE_HALF, spawn[1] + 1)
    hits = [s for s in solids if s["kind"] not in ("rim", "pad") and poly_gap(s["poly"], lane)[0] == 0]
    markers += [{"poly": s["poly"]} for s in hits]
    results.append(("CHECK 1 [CORRIDOR]", "FAIL" if hits else "PASS",
                    f"Solid objects inside the launch lane: {', '.join(s['name'] for s in hits)}" if hits
                    else f"Spawn-to-LaunchPad lane (X -{LANE_HALF:.0f}..{LANE_HALF:.0f}) is obstacle-free."))

    # CHECK 2: no gap between two solids that a player can reach is 0.5-10 studs wide, and no solid stands 0.5-10 studs
    # off a walk that is not its own (the pens stand along their neighbours' walks by design)
    pinch: list[str] = []
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if {a["kind"], b["kind"]} in ({"rim"}, {"rim", "gate"}):  # Gate_1 stands against the north rim by design
                continue
            d, mid = poly_gap(a["poly"], b["poly"])
            if PINCH[0] < d < PINCH[1] and w["reachable"](mid):
                pinch.append(f"{a['name']}-{b['name']} gap {d:.1f}")
                markers.append({"pt": mid})
    # Day 23: two stations standing flush side by side (gap <= FLUSH) share one front apron, so neither is checked
    # against the other's walk (the walk ends at its station's middle, beside its neighbour by design, like the pens)
    st_by = {s["name"]: s for s in w["stations"]}

    def side_by_side(a: dict, b: dict) -> bool:  # same facing, and b beside a (not in front of it or behind it)
        la, lb, off = st_by[a["name"]]["look"], st_by[b["name"]]["look"], sub(st_by[b["name"]]["p"], st_by[a["name"]]["p"])
        return la[0] * lb[0] + la[1] * lb[1] > 0.9995 and abs(off[0] * la[0] + off[1] * la[1]) < 0.5 * math.hypot(*off)
    row = {(a["name"], b["name"]) for a in solids for b in solids if a is not b and a["kind"] == b["kind"] == "station"
           and 0 < poly_gap(a["poly"], b["poly"])[0] <= FLUSH and side_by_side(a, b)}
    for s in solids:
        if s["kind"] in ("rim", "pen"):
            continue
        for name, a, b, width in w["walks"] + [w["runway"]]:
            d = seg_poly(a, b, s["poly"])[0] - width / 2
            if (s["name"], name) in row:
                continue
            if name != s["name"] and PINCH[0] < d < PINCH[1] and not (s["kind"] == "pad" and name != "Runway"):
                pinch.append(f"{s['name']} is {d:.1f} off {name}'s walk")
                markers.append({"poly": s["poly"]})
    results.append(("CHECK 2 [PINCH_GAPS]", "FAIL" if pinch else "PASS", "; ".join(pinch) if pinch else "No 0.5-10 stud pinch gaps found."))

    # CHECK 3: every pen faces the pad and has a clear walk and line of sight to it
    blocked: list[str] = []
    for p in w["pens"]:
        to_pad = sub(pad, p["c"])
        if (p["face"][0] * to_pad[0] + p["face"][1] * to_pad[1]) / math.hypot(*to_pad) < 0.999:
            blocked.append(f"Plot_{p['index']} does not face the pad")
        end = next(a for name, a, _, _ in w["walks"] if name == f"Plot_{p['index']}")  # where its spoke meets the pad's rim
        for s in solids:
            if s["name"] != f"Plot_{p['index']}" and s["kind"] != "rim" and seg_poly(p["gate"], end, s["poly"])[0] < SPOKE_W / 2:
                blocked.append(f"Plot_{p['index']} is blocked by {s['name']}")
                markers.append({"seg": (p["gate"], pad)})
    for st in w["stations"]:
        for s in solids if st["name"] in LATER else ():
            if s["name"] != st["name"] and seg_poly(spawn, st["front"], s["poly"])[0] < SPOKE_W / 2:
                blocked.append(f"the way from the spawn to {st['name']} is blocked by {s['name']}")
                markers.append({"seg": (spawn, st["front"])})
    if w["back_wall"]:
        blocked.append("Hub.luau builds a BackWall")
    walk = (w["ring"]["Radius"] - w["plot"] / 2 - w["pad_r"]) / speed
    results.append(("CHECK 3 [PLOT_PATHS]", "FAIL" if blocked else "PASS", "; ".join(blocked) if blocked else
                    f"All 8 pens face the launch pad with a clear walk to it ({walk:.1f} s from every gate)."))

    # CHECK 4: the stations are in the arriving player's view, face them and are a short walk away
    msgs, times, fail = [], [], False
    for s in w["stations"]:
        for label, at in (("Spawn", spawn), ("the landing point", w["return_point"])):
            secs = math.hypot(*sub(s["front"], at)) / speed
            times.append(f"{s['name']} {secs:.1f} s from {label}")
            limit = LATER.get(s["name"], 3.0)
            if secs > limit:
                fail = True
                msgs.append(f"{s['name']} is {secs:.1f} s from {label} (limit {limit:.0f} s)")
        to = sub(s["p"], spawn)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, -to[1] / math.hypot(*to)))))  # the spawn faces -Z
        if ang > 50.0 and s["name"] not in LATER:
            msgs.append(f"{s['name']} is {ang:.0f} degrees off the spawn's facing (out of the first view)")
        toward = sub(spawn, s["p"])
        if (s["look"][0] * toward[0] + s["look"][1] * toward[1]) / math.hypot(*toward) < 0.5:
            msgs.append(f"{s['name']} shows the spawn its side or back")
    results.append(("CHECK 4 [ACCESSIBILITY]", "FAIL" if fail else ("WARN" if msgs else "PASS"),
                    "; ".join(msgs) if msgs else "In the first view and on a walk: " + "; ".join(times) + "."))

    # CHECK 5: everything stands on the floor
    x0, z0, x1, z1 = w["floor"]
    out = [s["name"] for s in solids if s["kind"] != "rim" and any(not (x0 - 0.1 <= q[0] <= x1 + 0.1 and z0 - 0.1 <= q[1] <= z1 + 0.1) for q in s["poly"])]
    msg = [f"Outside HubFloor bounds: {', '.join(out)}"] if out else []
    over = [f"{a['name']}+{b['name']}" for i, a in enumerate(solids) for b in solids[i + 1:]
            if "rim" not in (a["kind"], b["kind"]) and poly_gap(a["poly"], b["poly"])[0] == 0]
    msg += [f"Overlapping: {', '.join(over)}"] if over else []
    results.append(("CHECK 5 [BOUNDS]", "FAIL" if msg else "PASS", "; ".join(msg) if msg else "All plots and structures fit cleanly inside HubFloor, none overlapping."))

    # CHECK 6: the training station's decor stays non-colliding
    plots_txt = PLOTS_LUAU.read_text(encoding="utf-8")
    i0, i1 = plots_txt.find('local rig = Util.Asset(ctx, "Props", "Workshop")'), plots_txt.find("-- the owner's floating face, name")
    if i0 < 0 or i1 < i0:
        results.append(("CHECK 6 [DECOR_COLLIDE]", "WARN", "Plots.luau: the training block's markers moved; this check read nothing."))
    elif re.search(r"Solid\s*=\s*true", plots_txt[i0:i1]):
        results.append(("CHECK 6 [DECOR_COLLIDE]", "FAIL", "Training rig sets Solid = true; must stay non-colliding."))
    else:
        results.append(("CHECK 6 [DECOR_COLLIDE]", "PASS", "Training rigs remain non-colliding."))

    # CHECK 7: every training spot is clear of the walks and of every other solid, and the spots are far enough apart
    # for the server's StationRadius to tell them apart. Every pen's sign is clear of the walks, the pens, the stations and the training gates
    bad: list[str] = []
    r = w["train_ring"]
    for p in w["pens"]:
        for name, a, b, width in w["walks"]:
            if seg_point(p["spot"], a, b)[0] < r + width / 2 + 2:
                bad.append(f"Plot_{p['index']}'s spot is on {name}'s walk")
        for s in solids:
            if s["name"] != f"Plot_{p['index']}" and s["kind"] != "rim" and seg_poly(p["spot"], p["spot"], s["poly"])[0] < r + 2:
                bad.append(f"Plot_{p['index']}'s spot is at {s['name']}")
        near = [s["name"] for s in solids if s["kind"] != "rim" and poly_gap(p["sign"], s["poly"])[0] == 0]
        near += [name + "'s walk" for name, a, b, width in w["walks"] if seg_poly(a, b, p["sign"])[0] < width / 2]
        near += [f"Plot_{q['index']}'s training gate" for q in w["pens"] if poly_gap(p["sign"], q["rig_poly"])[0] < 1]
        bad += [f"Plot_{p['index']}'s sign is at {n}" for n in near]
        for q in w["pens"]:
            if q["index"] > p["index"] and math.hypot(*sub(p["spot"], q["spot"])) <= 2 * w["station_r"]:
                bad.append(f"spots {p['index']} and {q['index']} are within two station radii")
    results.append(("CHECK 7 [TRAINING]", "FAIL" if bad else "PASS", "; ".join(bad) if bad else "All 8 training spots and pen signs are clear of the walks and of each other."))

    # CHECK 8: the boards of the week stand in the open air beyond the north rim, clear of the launch lane, whole in the picture of a player who has just arrived
    # (his camera: 12 behind the spawn, 8.4 over the floor, 15 degrees down, 70 degrees high), and neither a stand's name nor the
    # torii's column covers their rows once he stands on the pad
    b, bad = w["board"], []
    if max(q[1] for q in b["poly"]) > w["floor"][1] - 0.3:
        bad.append("they stand on the floor or in the rim")
    if min(abs(q[0]) for q in b["poly"]) < LANE_HALF - 0.5:
        bad.append("they reach into the launch lane")
    cam, pitch, high = (spawn[0], spawn[1] + 12), math.radians(15), 8.4
    for q in b["rows"]:
        ahead, up = cam[1] - q[1], b["HeadY"] + b["HeadH"] / 2 - high
        deep = ahead * math.cos(pitch) - up * math.sin(pitch)
        if (ahead * math.sin(pitch) + up * math.cos(pitch)) / deep > math.tan(math.radians(35)):
            bad.append("their head is over the upper edge of the first picture")
        if abs(q[0] - cam[0]) / deep > math.tan(math.radians(35)) * 16 / 9:
            bad.append("they run out of the first picture at the side")
    way = (pad[0], pad[1] + 12)
    for s in w["stations"]:
        half, top = 7.0, w["sign_top"].get({"SkyTree": "TREE", "DailyChest": "GIFT", "FrostStall": "FROST", "Airship": "PIER"}.get(s["name"], "STAND"))
        at = (s["p"][0] - s["look"][0] * 4, s["p"][1] - s["look"][1] * 4)
        k = (b["p"][1] - way[1]) / (at[1] - way[1])
        x0, x1 = (way[0] + (at[0] + e - way[0]) * k for e in (-half, half))
        left, right = min(q[0] for q in b["rows"]), max(q[0] for q in b["rows"])
        if s["name"] != "Airship" and x0 < right - 3 and x1 > left + 3 and high + (top - high) * k > b["Y"] - b["H"] / 2 + 3:
            bad.append(f"the name of {s['name']} hangs before them from {way}")
    for g in (g for g in solids if g["kind"] == "gate"):
        if any(seg_poly(way, q, g["poly"])[0] == 0 for q in b["rows"][:2]):
            bad.append(f"{g['name']} stands before them")
    results.append(("CHECK 8 [BOARDS]", "FAIL" if bad else "PASS", "; ".join(dict.fromkeys(bad)) if bad else f"The boards of the week stand beyond the rim, {math.hypot(*sub(b['p'], cam)):.0f} studs from a new player's camera, whole in his first picture."))
    return results, markers


# --------------------------------------------------------------------------------------------- the picture

def font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    for name in (("arialbd.ttf", "segoeuib.ttf") if bold else ("arial.ttf", "segoeui.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def render_blueprint(w: dict, results: list[tuple[str, str, str]], markers: list[dict], out_path: pathlib.Path) -> None:
    W, H, top, margin = 1800, 1400, 260, 14.0
    x0, z0, x1, z1 = w["floor"]
    scale = min((W - 80) / (x1 - x0 + 2 * margin), (H - top - 60) / (z1 - z0 + 2 * margin))
    ox, oy = (W - (x1 - x0 + 2 * margin) * scale) / 2, top + (H - top - 60 - (z1 - z0 + 2 * margin) * scale) / 2

    def pt(q: Pt) -> Pt:
        return ox + (q[0] - x0 + margin) * scale, oy + (q[1] - z0 + margin) * scale

    img = Image.new("RGB", (W, H), (16, 20, 30))
    dr = ImageDraw.Draw(img)
    f_big, f_mid, f_sm = font(30), font(17), font(15, False)

    def poly(pts: Poly, **kw) -> None:
        dr.polygon([pt(q) for q in pts], **kw)

    def disc(c: Pt, r: float, **kw) -> None:
        dr.ellipse([pt((c[0] - r, c[1] - r)), pt((c[0] + r, c[1] + r))], **kw)

    def line(a: Pt, b: Pt, **kw) -> None:
        dr.line([pt(a), pt(b)], **kw)

    pad, spawn = w["pad"], w["spawn"]
    # the floor, with the island's hills over its two south corners (everything farther than `seal` from the pad): drawn
    # on a layer of its own and cut to the floor's rectangle
    floor_px = [round(v) for v in (*pt((x0, z0)), *pt((x1, z1)))]
    main, dr = dr, ImageDraw.Draw(layer := Image.new("RGB", (W, H), (52, 104, 46)))
    poly(box(x0, z0, x1, w["side_end"] - 3), fill=(88, 156, 62))
    disc(pad, w["seal"], fill=(88, 156, 62))
    poly(box(-w["south_half"] + 3, pad[1], w["south_half"] - 3, z1), fill=(88, 156, 62))
    img.paste(layer.crop(floor_px), floor_px[:2])
    dr = main
    poly(box(x0, z0, x1, z1), outline=(236, 240, 248), width=3)
    for _, a, b, width in w["walks"] + [w["runway"]]:
        line(a, b, fill=(226, 218, 200), width=max(2, round(width * scale)))
    disc(spawn, 15, fill=(243, 227, 174), outline=(209, 169, 60), width=2)
    disc(pad, w["pad_r"], fill=(206, 208, 220), outline=(36, 96, 220), width=3)
    disc(pad, 14, fill=(36, 96, 220))
    disc(pad, 10, fill=(206, 208, 220))
    disc(pad, 2.6, fill=(255, 222, 70))
    half, pitch = w["plot"] / 2, math.radians(w["ring"]["Pitch"])  # the gardens between the pens and the wall behind them (Hub.luau; decor)
    tip = math.hypot(w["ring"]["Radius"] - half, half)
    for k in range(-4, 5):
        t = (pad[0] + math.sin(k * pitch) * tip, pad[1] + math.cos(k * pitch) * tip)
        sides = [k * pitch + (s * pitch / 2 if abs(k + s / 2) < 4 else 0) for s in (-1, 1)]
        poly([t] + [(t[0] + math.sin(a) * w["plot"], t[1] + math.cos(a) * w["plot"]) for a in sides], fill=(196, 120, 176))
    r = w["ring"]["Radius"] + half + 5
    dr.arc([pt((pad[0] - r, pad[1] - r)), pt((pad[0] + r, pad[1] + r))], 90 - math.degrees(4 * pitch), 90 + math.degrees(4 * pitch), fill=(232, 232, 240), width=round(4 * scale))
    for s in w["solids"]:
        if s["kind"] == "pen":
            p = next(p for p in w["pens"] if f"Plot_{p['index']}" == s["name"])
            poly(s["poly"], fill=(140, 222, 96), outline=ACCENT[p["index"] - 1], width=4)
            rt, g = (-p["face"][1], p["face"][0]), w["gate"] / 2
            line((p["gate"][0] - rt[0] * g, p["gate"][1] - rt[1] * g), (p["gate"][0] + rt[0] * g, p["gate"][1] + rt[1] * g), fill=(255, 242, 122), width=6)
            dr.text(pt(p["c"]), f"PEN {p['index']}", fill=(24, 70, 22), font=f_mid, anchor="mm")
            disc(p["spot"], w["train_ring"], outline=(255, 255, 255), width=2)
            poly(p["rig_poly"], outline=(255, 205, 70), width=2)
            disc(p["rig"], 1.7, fill=(255, 205, 70))
            poly(p["sign"], fill=ACCENT[p["index"] - 1], outline=(12, 16, 24), width=2)
        elif s["kind"] == "station":
            poly(s["poly"], fill=STATION_LOOK[s["name"]][0], outline=(12, 16, 24), width=3)
        elif s["kind"] in ("pad", "gate"):
            poly(s["poly"], fill=(255, 205, 70) if s["kind"] == "pad" else (244, 242, 248), outline=(12, 16, 24), width=2)
    poly(w["board"]["poly"], fill=(244, 246, 255), outline=(255, 205, 70), width=3)
    dr.text(pt((w["board"]["p"][0], w["board"]["p"][1] - 0.5)), "BOARDS OF THE WEEK", fill=(24, 44, 110), font=f_mid, anchor="mm")
    for s in w["stations"]:
        line(s["front"], (s["front"][0] + s["look"][0] * 10, s["front"][1] + s["look"][1] * 10), fill=(255, 90, 35), width=4)
        # over each stand's back; the Sky Tree's in front of it (its back meets Gate_1's column)
        lab_at = (s["p"][0] + 6, s["p"][1] + 10) if s["name"] == "SkyTree" else (s["p"][0], s["p"][1] - 15)
        dr.text(pt(lab_at), STATION_LOOK[s["name"]][1], fill=(255, 255, 255), font=f_mid, anchor="mm")
    disc(spawn, 2, fill=(42, 130, 255), outline=(255, 255, 255), width=2)
    dr.text(pt((spawn[0], spawn[1] + 8)), "SPAWN", fill=(39, 74, 138), font=f_mid, anchor="mm")
    dr.text(pt((pad[0], pad[1] - 24)), "LAUNCH PAD", fill=(255, 255, 255), font=f_mid, anchor="mm")
    disc(w["return_point"], 1.6, fill=(255, 255, 255), outline=(12, 16, 24), width=2)
    dr.text(pt((0, z0 + 4)), "GATE_1 (flights leave north)", fill=(255, 255, 255), font=f_sm, anchor="mm")
    for m in markers:
        if "poly" in m:
            poly(m["poly"], outline=(255, 40, 40), width=6)
        elif "pt" in m:
            disc(m["pt"], 4, outline=(255, 40, 40), width=5)
        else:
            line(*m["seg"], fill=(255, 40, 40), width=5)
    fails = sum(1 for _, st, _ in results if st == "FAIL")
    dr.text((28, 16), "CONSTELLATION HUB BLUEPRINT   " + ("ALL CHECKS PASS" if not fails else f"{fails} CHECK(S) FAIL"),
            fill=(95, 224, 138) if not fails else (255, 107, 107), font=f_big)
    for i, (name, status, detail) in enumerate(results):
        col = {"PASS": (95, 224, 138), "FAIL": (255, 107, 107), "WARN": (255, 200, 87)}[status]
        dr.text((28, 62 + 26 * i), f"[{status}] {name}: {detail}"[:215], fill=col, font=f_sm)
    dr.text((28, H - 30), "Green = pens (yellow = gate, white ring = training spot, gold dot = training tower) | pale = marble walks | blue / pink / leaf = "
            "station stands (orange = front) | mauve = gardens | dark green = hills over the floor | red = a failed check", fill=(170, 182, 205), font=f_sm)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def selftest() -> int:
    """each bad layout must trip the check named beside it (and the real layout must not)"""
    shop = r"WingShop = Vector3\.new\([^)]*\)"
    cases = [
        ("the shop in the launch lane", (shop, "WingShop = Vector3.new(10, 2, -60)"), "CHECK 1", "FAIL"),
        ("the shop on a pen's walk", (shop, "WingShop = Vector3.new(60, 2, -70)"), "CHECK 3", "FAIL"),
        ("the shop a long walk away", (shop, "WingShop = Vector3.new(120, 2, -100)"), "CHECK 4", "FAIL"),
        ("the shop turned away", (r"StationTurn = [\d.]+", "StationTurn = 170"), "CHECK 4", "WARN"),
        # Day 23: the Sky Tree is exempt from the Wing Shop's walk only while it stands flush beside it
        ("the Sky Tree 3 studs off the Wing Shop", (r"SkyTree = Vector3\.new\([^)]*\)", "SkyTree = Vector3.new(65.6, 2, -87.15)"), "CHECK 2", "FAIL"),
        ("the airship's pier 3 studs off the north rim", (r"Airship = Vector3\.new\([^)]*\)", "Airship = Vector3.new(101.5, 2, -98.4)"), "CHECK 2", "FAIL"),
        ("the airship's pier on pen 8's walk", (r"Airship = Vector3\.new\([^)]*\)", "Airship = Vector3.new(50, 2, -70)"), "CHECK 3", "FAIL"),
        ("gaps between the pens", (r"Pitch = [\d.]+", "Pitch = 25"), "CHECK 2", "FAIL"),
        ("pens overlapping", (r"Radius = [\d.]+", "Radius = 110"), "CHECK 5", "FAIL"),
        ("the boards in the launch lane", (r"Leaderboard = Vector3\.new\([^)]*\)", "Leaderboard = Vector3.new(40, 2, -119)"), "CHECK 8", "FAIL"),
        ("the boards on the floor", (r"Leaderboard = Vector3\.new\([^)]*\)", "Leaderboard = Vector3.new(47, 2, -112)"), "CHECK 8", "FAIL"),
        ("the boards behind the torii's column", (r"Leaderboard = Vector3\.new\([^)]*\)", "Leaderboard = Vector3.new(80, 2, -119)"), "CHECK 8", "FAIL"),
        ("the pen's sign in the way in", (r"PenSign = \{ At = Vector3\.new\([^)]*\)", "PenSign = { At = Vector3.new(4, 0, -19.6)"), "CHECK 7", "FAIL"),
        ("the pen's sign in the neighbour's gate", (r"PenSign = \{ At = Vector3\.new\([^)]*\)", "PenSign = { At = Vector3.new(16, 0, -30)"), "CHECK 7", "FAIL"),
    ]
    bad = 0
    for label, swap, check, want in cases:
        got = next(st for name, st, _ in evaluate_layout(parse_world(swap))[0] if name.startswith(check))
        ok = got == want
        bad += not ok
        print(f"[{'PASS' if ok else 'FAIL'}] selftest: {label} -> {check} {got} (want {want})")
    return bad


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Constellation hub layout & render qa/hub_blueprint.png")
    parser.add_argument("--warn-only", action="store_true", help="Exit 0 even if spatial checks fail")
    parser.add_argument("--selftest", action="store_true", help="Run some bad layouts through the checks and exit")
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.selftest:
        return selftest()

    world = parse_world()
    results, markers = evaluate_layout(world)
    render_blueprint(world, results, markers, OUT_PNG)

    fails = 0
    for name, status, detail in results:
        print(f"[{status}] {name}: {detail}")
        if status == "FAIL":
            fails += 1
    print(f"Blueprint written: {OUT_PNG}")
    return 0 if (args.warn_only or fails == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
