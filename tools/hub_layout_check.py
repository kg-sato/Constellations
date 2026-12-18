"""Static top-down spatial validator and blueprint renderer for the Constellation Hub.

Parses WorldConfig.luau, Hub.luau, and Plots.luau without needing Roblox Studio,
checks corridor clearance, pinch gaps, plot-to-spine paths, accessibility, bounds, and
prop collision flags, and writes a labeled top-down plan to qa/hub_blueprint.png.
"""
from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
from dataclasses import dataclass
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORLD_CONFIG = ROOT / "src" / "shared" / "Config" / "WorldConfig.luau"
HUB_LUAU = ROOT / "src" / "server" / "WorldBuilder" / "Hub.luau"
PLOTS_LUAU = ROOT / "src" / "server" / "WorldBuilder" / "Plots.luau"
OUT_PNG = ROOT / "qa" / "hub_blueprint.png"


@dataclass(frozen=True)
class Rect:
    """Axis-aligned 2D rectangle in world XZ studs."""

    name: str
    x0: float
    z0: float
    x1: float
    z1: float
    kind: str = "solid"
    facing: tuple[float, float] | None = None
    note: str = ""

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2.0

    @property
    def cz(self) -> float:
        return (self.z0 + self.z1) / 2.0

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def d(self) -> float:
        return self.z1 - self.z0


def rect_gap(a: Rect, b: Rect) -> float:
    """Euclidean distance between two axis-aligned rectangles (0 if touching/overlapping)."""
    dx = max(a.x0 - b.x1, b.x0 - a.x1, 0.0)
    dz = max(a.z0 - b.z1, b.z0 - a.z1, 0.0)
    return math.hypot(dx, dz)


def rects_overlap(a: Rect, b: Rect, pad: float = 0.0) -> bool:
    """True if rectangles overlap when expanded by pad."""
    return not (
        a.x1 + pad <= b.x0
        or b.x1 + pad <= a.x0
        or a.z1 + pad <= b.z0
        or b.z1 + pad <= a.z0
    )


def extract_vec3(text: str, key: str) -> tuple[float, float, float]:
    """Extract Vector3.new(x, y, z) assigned to `key`."""
    m = re.search(
        rf"\b{re.escape(key)}\s*=\s*Vector3\.new\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)",
        text,
    )
    if not m:
        raise ValueError(f"Could not parse Vector3 {key} from WorldConfig.luau")
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def extract_number(text: str, key: str) -> float:
    """Extract numeric literal assigned to `key`."""
    m = re.search(rf"\b{re.escape(key)}\s*=\s*([-\d.]+)", text)
    if not m:
        raise ValueError(f"Could not parse number {key} from WorldConfig.luau")
    return float(m.group(1))


def parse_world() -> dict:
    """Parse exact hub, plot, station, and walkway geometry from WorldConfig & Hub.luau."""
    wc = WORLD_CONFIG.read_text(encoding="utf-8")
    hub_txt = HUB_LUAU.read_text(encoding="utf-8")

    floor_c = extract_vec3(wc, "FloorCenter")
    floor_s = extract_vec3(wc, "FloorSize")

    m_spawn = re.search(
        r"\bSpawn\s*=\s*CFrame\.lookAt\(\s*Vector3\.new\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)\s*,\s*Vector3\.new\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)\s*\)",
        wc,
    )
    if not m_spawn:
        raise ValueError("Could not parse Hub.Spawn lookAt from WorldConfig.luau")
    spawn = tuple(float(m_spawn.group(i)) for i in (1, 2, 3))
    spawn_look = tuple(float(m_spawn.group(i)) for i in (4, 5, 6))

    launch_pad = extract_vec3(wc, "LaunchPad")
    launch_r = extract_number(wc, "LaunchPadRadius")
    wing_shop = extract_vec3(wc, "WingShop")
    daily_chest = extract_vec3(wc, "DailyChest")
    station_r = extract_number(wc, "StationRadius")
    plot_size = extract_vec3(wc, "PLOT_SIZE")

    # Plots block: frontX, northZ, gap, rows { 1, 0, 2, 3 }
    m_rows = re.search(r"for\s+i,\s*row\s+in\s*\{\s*([^}]+)\s*\}", wc)
    row_order = [int(x.strip()) for x in m_rows.group(1).split(",")] if m_rows else [1, 0, 2, 3]
    m_gap = re.search(r"local\s+size,\s*gap\s*=\s*WorldConfig\.PLOT_SIZE\.X\s*,\s*([-\d.]+)", wc)
    gap = float(m_gap.group(1)) if m_gap else 0.5
    m_fn = re.search(r"local\s+frontX,\s*northZ\s*=\s*([-\d.]+)\s*,\s*([-\d.]+)", wc)
    front_x = float(m_fn.group(1)) if m_fn else 50.0
    north_z = float(m_fn.group(2)) if m_fn else -89.5
    col_x = front_x + plot_size[0] / 2.0

    walk_speed = extract_number(wc, "WalkSpeed")
    m_ret = re.search(r"ReturnPoint\s*=\s*CFrame\.lookAt\(\s*Vector3\.new\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)", wc)
    return_point = tuple(float(m_ret.group(i)) for i in (1, 2, 3)) if m_ret else spawn

    def lua_table(name: str) -> dict[str, float]:
        """`local NAME = { A = 1, B = -2 }` in Hub.luau: the numbers the builder itself uses."""
        m = re.search(rf"local\s+{name}\s*=\s*\{{([^}}]*)\}}", hub_txt)
        if not m:
            raise ValueError(f"Could not parse {name} from Hub.luau")
        return {k: float(v) for k, v in re.findall(r"(\w+)\s*=\s*([-\d.]+)", m.group(1))}

    pav = lua_table("PAV")
    temple = lua_table("TEMPLE")

    m_gate = re.search(r"\bGate\s*=\s*([-\d.]+)", wc)
    gate_w = float(m_gate.group(1)) if m_gate else 14.0
    train_spot = extract_vec3(wc, "Spot")
    train_ring = extract_number(wc, "Ring")

    plots: list[dict] = []
    for i_idx, row in enumerate(row_order, start=1):
        z = north_z + plot_size[0] / 2.0 + row * (plot_size[0] + gap)
        plots.append({"index": 2 * i_idx - 1, "cx": -col_x, "cz": z, "fx": 1.0, "fz": 0.0})
        plots.append({"index": 2 * i_idx, "cx": col_x, "cz": z, "fx": -1.0, "fz": 0.0})

    # Compute walkways identically to Hub.luau (buildCore)
    hx, hz = floor_s[0] / 2.0, floor_s[2] / 2.0
    centre_x, centre_z = floor_c[0], floor_c[2]
    plaza_r = 15.0
    temple_z = centre_z + hz + 0.3 - 2.0 - temple["Back"]  # the terrace ends on the back rim's inner face
    walk_x = front_x - 14.5 - 2.5
    z_min = min(p["cz"] - plot_size[2] / 2.0 for p in plots)
    z_max = max(p["cz"] + plot_size[2] / 2.0 for p in plots)

    walkways = [
        Rect("Runway", launch_pad[0] - 6.0, launch_pad[2] + launch_r - 0.5, launch_pad[0] + 6.0, spawn[2] + 4.5, kind="walk"),
        Rect("SpineWalk", spawn[0] - 3.0, spawn[2] + plaza_r - 0.5, spawn[0] + 3.0, temple_z + temple["Front"] + 0.5, kind="walk"),
    ]
    for sx in (-1.0, 1.0):
        x_a, x_b = sx * (plaza_r - 0.5), sx * (walk_x - 2.5)
        walkways.append(Rect(f"CrossWalk_{'E' if sx > 0 else 'W'}", min(x_a, x_b), spawn[2] - 2.5, max(x_a, x_b), spawn[2] + 2.5, kind="walk"))
        walkways.append(Rect(f"FrontageWalk_{'E' if sx > 0 else 'W'}", sx * walk_x - 2.5, z_min, sx * walk_x + 2.5, z_max, kind="walk"))

    # Station pavilion footprint (Hub.luau PAV, in the station's frame: front = local -Z toward X 0): local X +-HalfW runs
    # along world Z, local Z Front..Back runs away from the runway along world X. No back wall (open on every side).
    def pavilion_rect(name: str, pos: tuple[float, float, float]) -> Rect:
        out = 1.0 if pos[0] >= 0 else -1.0  # away from the runway
        xa, xb = pos[0] + out * pav["Front"], pos[0] + out * pav["Back"]
        return Rect(name, min(xa, xb), pos[2] - pav["HalfW"], max(xa, xb), pos[2] + pav["HalfW"], kind="station", facing=(-out, 0.0))

    wing_rect = pavilion_rect("WingShop", wing_shop)
    chest_rect = pavilion_rect("DailyChest", daily_chest)
    for s in (wing_rect, chest_rect):  # the shop street: runway edge to the dais' front edge, 8 wide
        out = -s.facing[0]
        xa, xb = launch_pad[0] + out * 6.0, (s.x0 if out > 0 else s.x1)
        walkways.append(Rect(f"ShopStreet_{'E' if out > 0 else 'W'}", min(xa, xb), s.cz - 4.0, max(xa, xb), s.cz + 4.0, kind="walk"))

    # a solid wall inside a station would show up here (the Day 17 shrines had one each)
    back_walls: list[Rect] = []
    if re.search(r'Name\s*=\s*"BackWall"', hub_txt):
        back_walls = [Rect(f"{s.name}_BackWall", s.x0, s.z0, s.x1, s.z1, kind="wall") for s in (wing_rect, chest_rect)]

    # Temple terrace (Hub.luau buildTemple): as wide as the gap between the frontage walks, local Z Front..Back
    has_temple = "buildTemple(" in hub_txt and "--buildTemple" not in hub_txt
    solids: list[Rect] = [wing_rect, chest_rect]
    if has_temple:
        half = walk_x - 2.5
        solids.append(Rect("Temple", centre_x - half, temple_z + temple["Front"], centre_x + half, temple_z + temple["Back"], kind="temple", facing=(0.0, -1.0)))

    # PadPylon solids: x = pos.X +- (r + 3.5), z = pos.Z - 6 (approx 4x7)
    for sx in (-1.0, 1.0):
        px = launch_pad[0] + sx * (launch_r + 3.5)
        pz = launch_pad[2] - 6.0
        solids.append(Rect(f"PadPylon_{'E' if sx > 0 else 'W'}", px - 2.0, pz - 3.5, px + 2.0, pz + 3.5, kind="pylon"))

    # Floor bounds
    floor_rect = Rect("HubFloor", centre_x - hx, centre_z - hz, centre_x + hx, centre_z + hz, kind="floor")

    return {
        "floor": floor_rect,
        "spawn": spawn,
        "spawn_look": spawn_look,
        "launch_pad": launch_pad,
        "launch_r": launch_r,
        "station_r": station_r,
        "wing_shop": wing_shop,
        "daily_chest": daily_chest,
        "plots": plots,
        "plot_size": plot_size,
        "gate_w": gate_w,
        "train_spot": train_spot,
        "train_ring": train_ring,
        "walkways": walkways,
        "solids": solids,
        "back_walls": back_walls,
        "plaza_r": plaza_r,
        "walk_speed": walk_speed,
        "return_point": return_point,
    }


def evaluate_layout(world: dict) -> tuple[list[tuple[str, str, str]], list[dict]]:
    """Run all 6 spatial checks and collect visual issue markers."""
    results: list[tuple[str, str, str]] = []
    markers: list[dict] = []

    spawn = world["spawn"]
    pad = world["launch_pad"]
    floor = world["floor"]

    # CHECK 1: Sacred Spawn-to-Launch Corridor
    corridor = Rect("LaunchCorridor", pad[0] - 20.0, floor.z0 + 12.0, pad[0] + 20.0, spawn[2] - 1.0, kind="zone")  # blueprint Zone A
    corridor_hits = [s.name for s in world["solids"] if s.kind != "pylon" and rects_overlap(corridor, s)]
    if corridor_hits:
        results.append(("CHECK 1 [CORRIDOR]", "FAIL", f"Solid objects inside spawn-to-launch lane: {', '.join(corridor_hits)}"))
    else:
        results.append(("CHECK 1 [CORRIDOR]", "PASS", "Spawn-to-LaunchPad corridor (X -20..20) is obstacle-free."))

    # CHECK 2: Pinch-Gap Ban (0.5 < d < 10.0 studs between solid stations/temples and walkways or other solids)
    pinch_hits: list[str] = []
    stations_and_temples = [s for s in world["solids"] if s.kind in ("station", "temple")]
    # Day 19: against every walkway (a station stands flush on a walk or 10+ studs from it) and every pen's fence
    ps = world["plot_size"]
    pens = [Rect(f"Plot_{p['index']}", p["cx"] - ps[0] / 2.0, p["cz"] - ps[2] / 2.0, p["cx"] + ps[0] / 2.0, p["cz"] + ps[2] / 2.0, kind="plot") for p in world["plots"]]
    for s in stations_and_temples:
        for w in world["walkways"] + pens:
            g = rect_gap(s, w)
            if 0.4 < g < 10.0:
                pinch_hits.append(f"{s.name} <-> {w.name}: {g:.1f} studs")
                markers.append({"type": "pinch", "a": s, "b": w, "label": f"{g:.1f}s pinch!"})
    for i, a in enumerate(stations_and_temples):
        for b in stations_and_temples[i + 1 :]:
            g = rect_gap(a, b)
            if 0.4 < g < 10.0:
                pinch_hits.append(f"{a.name} <-> {b.name}: {g:.1f} studs")
                markers.append({"type": "pinch", "a": a, "b": b, "label": f"{g:.1f}s gap"})
    if pinch_hits:
        results.append(("CHECK 2 [PINCH_GAPS]", "FAIL", "; ".join(pinch_hits)))
    else:
        results.append(("CHECK 2 [PINCH_GAPS]", "PASS", "No 0.5-10 stud pinch gaps found."))

    # CHECK 3: Plot-to-Spine Unobstructed Path & Sightline
    plot_half_x = world["plot_size"][0] / 2.0
    blocked_plots: list[str] = []
    for p in world["plots"]:
        gate_x = p["cx"] + p["fx"] * plot_half_x
        gate_z = p["cz"]
        # Corridor 10 studs wide from gate to SpineWalk X=0
        x_lo, x_hi = min(0.0, gate_x), max(0.0, gate_x)
        # Trim 2 studs off gate edge
        path_rect = Rect(f"Plot_{p['index']}_Path", x_lo + 2.0, gate_z - 5.0, x_hi - 2.0, gate_z + 5.0, kind="path")
        hits = [s.name for s in stations_and_temples if rects_overlap(path_rect, s)]
        if hits:
            blocked_plots.append(f"Plot_{p['index']} (Z={gate_z:.1f}) blocked by {', '.join(hits)}")
            markers.append({"type": "blocked_path", "rect": path_rect, "label": f"Plot {p['index']} blocked"})
    if blocked_plots:
        results.append(("CHECK 3 [PLOT_PATHS]", "FAIL", "; ".join(blocked_plots)))
    else:
        results.append(("CHECK 3 [PLOT_PATHS]", "PASS", "All 8 plot gates have direct clear paths to the central spine."))

    # CHECK 4: Accessibility & Sightline
    acc_msgs: list[str] = []
    times: list[str] = []
    acc_fail = False
    for s in [x for x in world["solids"] if x.kind == "station"]:
        # Nearest walkway distance
        min_walk = min(rect_gap(s, w) for w in world["walkways"])
        if min_walk > world["station_r"] - 2.0:
            acc_fail = True
            acc_msgs.append(f"{s.name} too far from nearest walkway ({min_walk:.1f} > {world['station_r'] - 2:.0f})")
        # Behind spawn check (spawn faces -Z, so +Z > spawn.Z + 40 is far behind spawn)
        dz_behind = s.cz - spawn[2]
        if dz_behind > 40.0:
            acc_msgs.append(f"{s.name} sits {dz_behind:.0f} studs behind Spawn (invisible on arrival)")
        # Day 19 (owner: "the shop and wing are accessible in 3 seconds near the playing section"): straight-line walk to
        # the station's open front from the spawn and from where a flight lands, at the hub walk speed
        front = (s.cx + s.facing[0] * s.w / 2.0, s.cz + s.facing[1] * s.d / 2.0)
        for label, at in (("Spawn", spawn), ("the landing point", world["return_point"])):
            secs = math.hypot(front[0] - at[0], front[1] - at[2]) / world["walk_speed"]
            times.append(f"{s.name} {secs:.1f} s from {label}")
            if secs > 3.0:
                acc_fail = True
                acc_msgs.append(f"{s.name} is {secs:.1f} s from {label} (limit 3 s)")
        # in the arriving player's view: within 50 degrees of the spawn's facing (a 16:9 screen shows about 51 each side)
        look = (world["spawn_look"][0] - spawn[0], world["spawn_look"][2] - spawn[2])
        to = (s.cx - spawn[0], s.cz - spawn[2])
        cosang = (look[0] * to[0] + look[1] * to[1]) / (math.hypot(*look) * math.hypot(*to))
        ang = math.degrees(math.acos(max(-1.0, min(1.0, cosang))))
        if ang > 50.0:
            acc_msgs.append(f"{s.name} is {ang:.0f} degrees off the spawn's facing (out of the first view)")
    status_4 = "FAIL" if acc_fail else ("WARN" if acc_msgs else "PASS")
    results.append(("CHECK 4 [ACCESSIBILITY]", status_4, "; ".join(acc_msgs) if acc_msgs else "In the first view and on a walk: " + "; ".join(times) + "."))

    # CHECK 5: Floor Bounds
    out_of_bounds: list[str] = []
    for p in world["plots"]:
        px0, px1 = p["cx"] - world["plot_size"][0] / 2.0, p["cx"] + world["plot_size"][0] / 2.0
        pz0, pz1 = p["cz"] - world["plot_size"][2] / 2.0, p["cz"] + world["plot_size"][2] / 2.0
        if px0 < floor.x0 - 0.1 or px1 > floor.x1 + 0.1 or pz0 < floor.z0 - 0.1 or pz1 > floor.z1 + 0.1:
            out_of_bounds.append(f"Plot_{p['index']}")
    for s in world["solids"]:
        if s.x0 < floor.x0 - 0.1 or s.x1 > floor.x1 + 0.1 or s.z0 < floor.z0 - 0.1 or s.z1 > floor.z1 + 0.1:
            out_of_bounds.append(s.name)
    if out_of_bounds:
        results.append(("CHECK 5 [BOUNDS]", "FAIL", f"Outside HubFloor bounds: {', '.join(out_of_bounds)}"))
    else:
        results.append(("CHECK 5 [BOUNDS]", "PASS", "All plots and structures fit cleanly inside HubFloor."))

    # CHECK 6: Training Decor Collision Hygiene
    plots_txt = PLOTS_LUAU.read_text(encoding="utf-8")
    train_chunk = plots_txt[plots_txt.find("local rig = Util.Model(\"TrainRig\"") : plots_txt.find("-- Banner (REF-007)")]
    if re.search(r"Solid\s*=\s*true", train_chunk):
        results.append(("CHECK 6 [DECOR_COLLIDE]", "FAIL", "Training rig/sign sets Solid = true; must stay non-colliding."))
    else:
        results.append(("CHECK 6 [DECOR_COLLIDE]", "PASS", "Training rigs, rings, and signs remain non-colliding."))

    return results, markers


def render_blueprint(world: dict, results: list[tuple[str, str, str]], markers: list[dict], out_path: pathlib.Path) -> None:
    """Render labeled top-down 1400x1400 architectural blueprint PNG."""
    W, H = 1400, 1400
    pad_top, pad_side, pad_bot = 140, 100, 110
    draw_w = W - 2 * pad_side
    draw_h = H - pad_top - pad_bot

    floor: Rect = world["floor"]
    margin = 16.0
    world_w = floor.w + 2 * margin
    world_d = floor.d + 2 * margin
    scale = min(draw_w / world_w, draw_h / world_d)
    ox = pad_side + (draw_w - world_w * scale) / 2.0
    oy = pad_top + (draw_h - world_d * scale) / 2.0
    wx0, wz0 = floor.x0 - margin, floor.z0 - margin

    def pt(x: float, z: float) -> tuple[float, float]:
        return ox + (x - wx0) * scale, oy + (z - wz0) * scale

    def box(r: Rect) -> tuple[float, float, float, float]:
        p0 = pt(r.x0, r.z0)
        p1 = pt(r.x1, r.z1)
        return (p0[0], p0[1], p1[0], p1[1])

    img = Image.new("RGB", (W, H), (14, 18, 28))
    dr = ImageDraw.Draw(img, "RGBA")
    try:
        font_lg = ImageFont.truetype("arialbd.ttf", 22)
        font_md = ImageFont.truetype("arialbd.ttf", 14)
        font_sm = ImageFont.truetype("arial.ttf", 12)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    # Header bar
    fails = sum(1 for _, st, _ in results if st == "FAIL")
    warns = sum(1 for _, st, _ in results if st == "WARN")
    hdr_col = (220, 60, 60) if fails else ((230, 170, 50) if warns else (50, 195, 110))
    dr.rectangle([0, 0, W, 112], fill=(20, 25, 38))
    dr.line([(0, 112), (W, 112)], fill=hdr_col, width=3)
    dr.text((28, 14), f"CONSTELLATION HUB BLUEPRINT  |  FAIL: {fails}   WARN: {warns}", fill=(245, 248, 255), font=font_lg)
    y_txt = 44
    for name, st, msg in results[:3]:
        c = (255, 105, 105) if st == "FAIL" else ((255, 205, 90) if st == "WARN" else (110, 235, 155))
        dr.text((28, y_txt), f"[{st}] {name}: {msg[:110]}", fill=c, font=font_sm)
        y_txt += 20

    # Floor slab
    dr.rectangle(box(floor), fill=(238, 232, 218), outline=(140, 155, 185), width=3)

    # Grid lines every 20 studs
    gx = math.ceil(floor.x0 / 20.0) * 20.0
    while gx <= floor.x1:
        x_p, _ = pt(gx, floor.z0)
        _, y0_p = pt(gx, floor.z0)
        _, y1_p = pt(gx, floor.z1)
        dr.line([(x_p, y0_p), (x_p, y1_p)], fill=(215, 210, 198), width=1)
        dr.text((x_p - 12, y0_p - 18), f"{int(gx)}", fill=(155, 165, 190), font=font_sm)
        gx += 20.0
    gz = math.ceil(floor.z0 / 20.0) * 20.0
    while gz <= floor.z1:
        x0_p, y_p = pt(floor.x0, gz)
        x1_p, _ = pt(floor.x1, gz)
        dr.line([(x0_p, y_p), (x1_p, y_p)], fill=(215, 210, 198), width=1)
        dr.text((x0_p - 38, y_p - 7), f"{int(gz)}", fill=(155, 165, 190), font=font_sm)
        gz += 20.0

    # Launch direction label at -Z
    nx, ny = pt(floor.cx, floor.z0 - 8)
    dr.text((nx - 140, ny - 22), "▲  -Z  FLIGHT CORRIDOR (Gate_1)  ▲", fill=(100, 215, 255), font=font_md)

    # Walkways
    for w in world["walkways"]:
        dr.rectangle(box(w), fill=(215, 232, 252), outline=(120, 165, 225), width=2)

    # Plaza disc
    sp = world["spawn"]
    pr = world["plaza_r"] * scale
    spx, spy = pt(sp[0], sp[2])
    dr.ellipse([spx - pr, spy - pr, spx + pr, spy + pr], fill=(248, 236, 195), outline=(215, 175, 70), width=2)
    # Spawn sightline cone (-Z)
    cone_len = 46.0 * scale
    dr.polygon([(spx, spy), (spx - cone_len * 0.55, spy - cone_len), (spx + cone_len * 0.55, spy - cone_len)], fill=(80, 215, 255, 42))
    dr.ellipse([spx - 7, spy - 7, spx + 7, spy + 7], fill=(40, 130, 255), outline=(255, 255, 255), width=2)
    dr.text((spx + 10, spy - 8), "SPAWN", fill=(30, 75, 160), font=font_md)

    # LaunchPad
    lp = world["launch_pad"]
    lr = world["launch_r"] * scale
    lpx, lpy = pt(lp[0], lp[2])
    dr.ellipse([lpx - lr, lpy - lr, lpx + lr, lpy + lr], fill=(175, 240, 255, 190), outline=(20, 165, 220), width=3)
    dr.text((lpx - 44, lpy - 8), "LAUNCH PAD", fill=(10, 80, 120), font=font_md)

    # Plots + TrainSpots + Gates
    ps_half = world["plot_size"][0] / 2.0
    gw_half = world["gate_w"] / 2.0
    ts_local = world["train_spot"]
    for p in world["plots"]:
        pr_rect = Rect(f"Plot_{p['index']}", p["cx"] - ps_half, p["cz"] - ps_half, p["cx"] + ps_half, p["cz"] + ps_half)
        dr.rectangle(box(pr_rect), fill=(155, 228, 118), outline=(55, 135, 50), width=3)
        # Gate opening highlight on front edge
        gx = p["cx"] + p["fx"] * ps_half
        gp0 = pt(gx, p["cz"] - gw_half)
        gp1 = pt(gx, p["cz"] + gw_half)
        dr.line([gp0, gp1], fill=(255, 245, 120), width=6)
        pcx, pcz = pt(p["cx"], p["cz"])
        dr.text((pcx - 24, pcz - 8), f"PLOT {p['index']}", fill=(20, 70, 20), font=font_md)
        # TrainSpot circle: world offset along facing (-Z local -> facing)
        fx, fz = p["fx"], p["fz"]
        # local -Z = (fx, fz), local +X = (fz, -fx)
        t_wx = p["cx"] + fx * (-ts_local[2]) + fz * ts_local[0]
        t_wz = p["cz"] + fz * (-ts_local[2]) + (-fx) * ts_local[0]
        tx, ty = pt(t_wx, t_wz)
        tr_px = world["train_ring"] * scale
        dr.ellipse([tx - tr_px, ty - tr_px, tx + tr_px, ty + tr_px], outline=(80, 120, 220), width=2)

    # Blocked plot path overlays (drawn under stations)
    for mk in markers:
        if mk["type"] == "blocked_path":
            dr.rectangle(box(mk["rect"]), fill=(255, 65, 65, 70), outline=(235, 45, 45, 220), width=2)

    # Solid stations, temple, pylons + arrows
    for s in world["solids"]:
        if s.kind == "station":
            col, out_col = (130, 195, 255), (30, 95, 185)
        elif s.kind == "temple":
            col, out_col = (225, 215, 245), (105, 80, 165)
        else:
            col, out_col = (120, 225, 255), (30, 145, 190)
        dr.rectangle(box(s), fill=col, outline=out_col, width=3)
        sx, sy = pt(s.cx, s.cz)
        dr.text((sx - 34, pt(s.cx, s.z0)[1] + 6), s.name, fill=(15, 25, 45), font=font_md)
        if s.facing:
            ax, ay = pt(s.cx + s.facing[0] * 14.0, s.cz + s.facing[1] * 14.0)
            dr.line([(sx, sy), (ax, ay)], fill=(255, 85, 35), width=3)
            dr.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=(255, 85, 35))

    # Back walls highlighted dark navy
    for bw in world["back_walls"]:
        dr.rectangle(box(bw), fill=(35, 45, 75), outline=(255, 120, 50), width=2)

    # Pinch markers
    for mk in markers:
        if mk["type"] == "pinch":
            a, b = mk["a"], mk["b"]
            mx = (min(a.x1, b.x1) + max(a.x0, b.x0)) / 2.0
            mz = (max(a.z0, b.z0) + min(a.z1, b.z1)) / 2.0
            px_m, py_m = pt(mx, mz)
            dr.ellipse([px_m - 8, py_m - 8, px_m + 8, py_m + 8], fill=(255, 50, 50, 230), outline=(255, 255, 255), width=2)
            tw = len(mk["label"]) * 7 + 10
            dr.rectangle([px_m - tw / 2, py_m - 26, px_m + tw / 2, py_m - 11], fill=(24, 14, 18, 215), outline=(255, 80, 80), width=1)
            dr.text((px_m - tw / 2 + 5, py_m - 25), mk["label"], fill=(255, 130, 130), font=font_sm)

    # Bottom footer summary
    dr.rectangle([0, H - 92, W, H], fill=(20, 25, 38))
    dr.line([(0, H - 92), (W, H - 92)], fill=(65, 80, 110), width=2)
    y_f = H - 82
    for name, st, msg in results[3:]:
        c = (255, 105, 105) if st == "FAIL" else ((255, 205, 90) if st == "WARN" else (110, 235, 155))
        dr.text((28, y_f), f"[{st}] {name}: {msg[:115]}", fill=c, font=font_sm)
        y_f += 22
    dr.text(
        (28, H - 20),
        "Legend: Green=Plots (Yellow=Gate, Blue circle=TrainSpot) | PaleBlue=Walkways | Blue/Purple=Solid Stations & Temple | Dark=BackWall | Red=Pinch/Blocked",
        fill=(170, 182, 205),
        font=font_sm,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Constellation hub layout & render qa/hub_blueprint.png")
    parser.add_argument("--warn-only", action="store_true", help="Exit 0 even if spatial checks fail")
    args = parser.parse_args(list(argv) if argv is not None else None)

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
