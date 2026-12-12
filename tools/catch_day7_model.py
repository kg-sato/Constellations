"""Day 7 catch model (no Studio needed): replays the hero catch of CutsceneClient frame by frame in Python, old (Day 6)
against new (Day 7), with the constants read from the Luau source, and checks that no beat length changed.
    python3 tools/catch_day7_model.py
-> qa/catch_day7/timeline.png (rider height, mount contact surface, gap between them, rider vertical speed, mount
   pitch, around contact), qa/catch_day7/report.txt (continuity numbers, beat totals old vs new, mount kinds).
Old = git HEAD's src/client/CutsceneClient.luau (read with `git show`, nothing is written to git). The swoop's start
point depends on the camera, so the model uses one typical start offset for both versions."""
import json, math, pathlib, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = "src/client/CutsceneClient.luau"
OUT = ROOT / "qa" / "catch_day7"
OUT.mkdir(parents=True, exist_ok=True)

new_src = (ROOT / SRC).read_text(encoding="utf-8")
try:
    old_src = subprocess.run(["git", "show", "HEAD:" + SRC], cwd=ROOT, capture_output=True, text=True, check=True).stdout
except Exception as e:  # noqa: BLE001
    sys.exit("cannot read HEAD's CutsceneClient: %s" % e)


def num(src, name):
    m = re.search(r"^local\s+%s\s*=\s*(.+?)\s*(?:--.*)?$" % re.escape(name), src, re.M)
    if not m:
        raise SystemExit("constant %s not found" % name)
    expr = m.group(1).replace("math.rad(", "math.radians(")
    if name != "HERO_SWOOP":
        expr = re.sub(r"\bHERO_SWOOP\b", repr(num(src, "HERO_SWOOP")), expr)
    return eval(expr, {"math": math})  # noqa: S307 (our own constants)


def tuple_consts(src, names):
    m = re.search(r"local\s+" + r",\s*".join(names) + r"\s*=\s*([^\n]+)", src)
    vals = [eval(v.replace("math.pi", str(math.pi)), {"math": math}) for v in m.group(1).split("--")[0].split(",")]  # noqa: S307
    return dict(zip(names, vals))


def table(src, name):
    m = re.search(r"local\s+%s\s*=\s*\{([^}]*)\}" % name, src)
    return [eval(v.replace("math.pi", str(math.pi)), {"math": math}) for v in m.group(1).split(",")]  # noqa: S307


C = {k: num(new_src, k) for k in ["HERO_SWOOP", "CATCH_AT", "CATCH_ANTIC", "CATCH_SLOW", "CATCH_RECLINE", "CATCH_UPRIGHT",
                                  "CATCH_W", "CATCH_PITCH", "STAND_DROP", "SCALE_EASE"]}
C.update(tuple_consts(new_src, ["CATCH_DIP", "CATCH_DIP_T"]))
C["CATCH_LEAD_T"] = num(new_src, "CATCH_LEAD_T")
C.update(tuple_consts(new_src, ["CATCH_LIFT", "CATCH_LIFT_AT", "CATCH_LIFT_DUR"]))
PW, PTAU = 2 * math.pi / 0.6, 0.6 / (2 * math.log(2))
PT1 = math.atan(PW * PTAU) / PW
PNORM = math.exp(-PT1 / PTAU) * math.sin(PW * PT1)


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# the case plotted: a Legendary Cosmic Lion at Normal size (SeatY 3.018, scaled to the Legendary MOUNT_MIN_SEAT 4.4)
MIN_SEAT = table(new_src, "MOUNT_MIN_SEAT")
SEAT1, HEIGHT1, LEN1 = 3.018, 4.284, 7.56
K = min(2, MIN_SEAT[4] / SEAT1)
SEAT = SEAT1 * K  # petTop at the reveal scale
# fall speed when the hero dives (ladder: f.target = min(18, 70 / pre))
pre = 0.45 + 0.55 + 0.35 + 2 + sum(0.36 + 0.03 * r for r in range(1, 6))
V_FALL = min(30 * 0.6, 70 / pre)
P0 = (-26.0, 22.0, 30.0)  # a typical top-corner start (swoopStart(side, 40, 0.85)) as an offset from the rider


def kind_of(seat, h, ln):
    return "stand" if seat / h >= 0.8 or ln < 0.6 * h else "sit"


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def simulate(version, fps, t_end=3.0):
    """frames from the start of the swoop; returns rows (t, riderY, petSurfaceY, gap, riderVy, pitchDeg)"""
    dt = 1.0 / fps
    rows = []
    y, vy, scale, v = 0.0, 0.0, 1.0, V_FALL
    side = 1
    if version == "new":
        kind = kind_of(SEAT1, HEIGHT1, LEN1)
        drop = 1.25 if kind == "sit" else C["STAND_DROP"]
        seat_off = (0.0, -drop - SEAT * 0.92, 0.0)
        p1 = (side * 8, 2, 6)
        p2 = (-side * 2.5, seat_off[1] - 4.5, -1.5)
        contact = C["CATCH_AT"]
    else:
        drop = 3.0
        seat_off = (0.0, -3 - SEAT * 0.92, 0.0)
        end = (0.0, -6.0, 0.0)
        ctrl = lerp3(end, (side * 11, -15, -9), 1)
        contact = C["HERO_SWOOP"] - 0.04
    t, caught, catch_t, catch_at, hover, upright = 0.0, False, 0.0, None, None, 0.0
    sc_from, sc_goal, sc_t, sc_dur = 1.0, (C["CATCH_SLOW"] if version == "new" else 0.3), 0.0, (C["CATCH_ANTIC"] if version == "new" else 0.0)
    if sc_dur == 0:
        scale = sc_goal
    pet_off = None
    while t < t_end - 1e-9:
        t += dt
        # time scale
        if sc_t < sc_dur:
            sc_t = min(sc_dur, sc_t + dt)
            scale = sc_from + (sc_goal - sc_from) * sm(sc_t / sc_dur)
        else:
            scale = sc_goal
        if not caught and t >= contact - 1e-9:
            caught = True
            catch_t, catch_at = 0.0, y
            lead = 2 * max(0.0, -vy) / C["CATCH_W"]
            simulate.catch_t0[(version, fps)] = t - dt  # the spring starts from this frame's start
            hover = y + 3.0
        pitch = 0.0
        if not caught:
            sdt = dt * scale
            y -= v * sdt
            vy = -v * scale
            u = min(1.0, t / (contact if version == "new" else C["HERO_SWOOP"]))
            if version == "new":
                e = 1 - (1 - u) ** 2
                m = 1 - e
                q = tuple(P0[i] * m ** 3 + p1[i] * 3 * m * m * e + p2[i] * 3 * m * e * e + seat_off[i] * e ** 3 for i in range(3))
            else:
                e = u * u * (3 - 2 * u)
                q = lerp3(lerp3(P0, ctrl, e), lerp3(ctrl, end, e), e)
            pet_off = q
        else:
            if version == "new":
                n = max(1, math.ceil(dt * 240))
                h = dt / n
                w = C["CATCH_W"]
                for _ in range(n):  # as the Luau: the target sampled in each sub-step
                    catch_t += h
                    goal = catch_at + (hover - catch_at) * sm((catch_t - C["CATCH_LIFT_AT"]) / C["CATCH_LIFT_DUR"])
                    x = catch_t / C["CATCH_DIP_T"]
                    goal -= C["CATCH_DIP"] * x * x * math.exp(2 * (1 - x)) + lead * math.exp(-catch_t / C["CATCH_LEAD_T"])
                    vy += ((goal - y) * w * w - vy * 2 * w) * h
                    y += vy * h
                if catch_t < 3:
                    pitch = -C["CATCH_PITCH"] / PNORM * math.exp(-catch_t / PTAU) * math.sin(PW * catch_t)
                pet_off = seat_off
            else:
                catch_t += dt
                ny = y + (hover - y) * (1 - math.exp(-5 * dt))
                vy = (ny - y) / dt
                y = ny
                # the swoop still runs to 0.9 s, then the offset snaps to the seat (the snap happened at the catch frame)
                pet_off = seat_off
        pet_surface = y + pet_off[1] + SEAT * 0.92
        rider_contact = y - drop
        gap = math.sqrt(pet_off[0] ** 2 + (pet_surface - rider_contact) ** 2 + pet_off[2] ** 2)
        rows.append((t, y, pet_surface, gap, vy, math.degrees(pitch)))
    simulate.catch_y[(version, fps)] = catch_at
    return rows, contact


simulate.catch_y = {}
simulate.catch_t0 = {}


def jumps(rows, contact, col, window=0.25):
    """largest frame-to-frame change of a column near contact, and of its rate (a velocity or acceleration spike)"""
    sel = [r for r in rows if contact - window <= r[0] <= contact + window]
    d = [abs(b[col] - a[col]) for a, b in zip(sel, sel[1:])]
    return max(d) if d else 0.0


lines = []
lines.append("Day 7 catch model, constants read from %s" % SRC)
lines.append("case: Legendary Cosmic Lion, Normal size, mount scale %.2f, seat %.2f studs, fall %.1f studs/s" % (K, SEAT, V_FALL))
lines.append("")
lines.append("continuity near contact (largest change between two frames within 0.25 s of contact)")
lines.append("%-6s %-5s %14s %14s %16s %16s" % ("ver", "fps", "rider y", "mount y", "rider vy", "gap"))
res = {}
for ver in ("old", "new"):
    for fps in (30, 60, 144):
        rows, contact = simulate(ver, fps)
        res[(ver, fps)] = (rows, contact)
        lines.append("%-6s %-5d %11.3f st %11.3f st %11.2f st/s %13.3f st" % (ver, fps, jumps(rows, contact, 1), jumps(rows, contact, 2), jumps(rows, contact, 4), jumps(rows, contact, 3)))
for ver in ("old", "new"):
    rows, contact = res[(ver, 60)]
    after = [r for r in rows if r[0] >= contact]
    dip = min(r[1] for r in after) - after[0][1]
    lines.append("%s: rider dips %.2f studs below contact, ends %.2f above it; mount pitch range %.1f .. %.1f deg" % (
        ver, -dip, rows[-1][1] - after[0][1], min(r[5] for r in rows), max(r[5] for r in rows)))
# frame-rate independence of the new spring (heights relative to the contact point: the fall before contact is the
# existing per-frame integration, the same in old and new)
def rel(fps):
    rows, _ = res[("new", fps)]
    y0, t0 = simulate.catch_y[("new", fps)], simulate.catch_t0[("new", fps)]
    return {round(r[0] - t0, 4): r[1] - y0 for r in rows if r[0] > t0}


# aligned on the frame the spring starts in (contact itself lands on the first frame at or after CATCH_AT, which is up
# to one frame apart between rates, as every beat in the reveal)
r60, r30 = rel(60), rel(30)
diffs = [abs(v - r60[k]) for k, v in r30.items() if k in r60]
lines.append("new spring after contact, 30 fps vs 60 fps at the same instants: largest difference %.3f studs" % max(diffs))

# beat totals: every wait()/sleep() literal in play() must be the same list, and the totals the same
def waits(src):
    body = src[src.index("local function play("):src.index("-- Starts the reveal")]
    return re.findall(r"\bwait\(([^()]*(?:\([^()]*\))?[^()]*)\)", body)


wo, wn = waits(old_src), waits(new_src)
norm = lambda w: [x.replace("CATCH_AT", "HERO_SWOOP - 0.04").replace(" ", "") for x in w if x.strip() != "seconds"]
lines.append("")
lines.append("wait() calls in play(): old %d, new %d; same durations in the same order: %s" % (len(norm(wo)), len(norm(wn)), norm(wo) == norm(wn)))
if norm(wo) != norm(wn):
    import difflib
    lines.extend("  " + d for d in difflib.unified_diff(norm(wo), norm(wn), lineterm="", n=0))


def total(src, rank, tier):
    L = tuple_consts(src, ["LADDER_SETTLE", "LADDER_GAP", "LADDER_GAP_STEP", "LADDER_TRY", "LADDER_LOCK"])
    hold = table(src, "HERO_HOLD")[rank - 1]
    sw = num(src, "HERO_SWOOP") - 0.04
    lad = L["LADDER_SETTLE"] + sum(L["LADDER_GAP"] + L["LADDER_GAP_STEP"] * r for r in range(1, rank + 1)) + (L["LADDER_TRY"] if rank < 7 else 0) + L["LADDER_LOCK"]
    beat = {"Pop": sw, "GoldBeam": 0.75 + 0.25 + sw + 0.35, "DarkOrbit": 0.75 + 0.25 + 0.7 + 0.12 + sw + 0.58,
            "Blackout": 0.6 + 0.5 + 0.4 + 5 * 0.18 + sw + 0.9}[tier]
    return lad + beat + hold


lines.append("")
lines.append("reveal length to the end of the hero moment, sum of beats (frame overshoot not counted; Day 6 measured")
lines.append("Common 4.86 s and Secret 13.73 s with tools/reveal_time.py)")
lines.append("%-10s %8s %8s" % ("rarity", "old s", "new s"))
for name, rank, tier in [("Common", 1, "Pop"), ("Epic", 4, "Pop"), ("Legendary", 5, "GoldBeam"), ("Mythic", 6, "DarkOrbit"), ("Secret", 7, "Blackout")]:
    lines.append("%-10s %8.2f %8.2f" % (name, total(old_src, rank, tier), total(new_src, rank, tier)))

# mount kinds from the built pets' JSON (SeatY = seat_y; box at Normal size)
lines.append("")
lines.append("mount kind per pet (CutsceneClient.mountKind; sit = astride, stand = on its back or head)")
for p in sorted((ROOT / "assets" / "models" / "SculptPets").glob("*.json")):
    d = json.loads(p.read_text())
    if "seat_y" in d:
        lines.append("  %-17s seat %.2f / height %.2f = %.2f, length/height %.2f -> %s" % (
            d["id"], d["seat_y"], d["height"], d["seat_y"] / d["height"], d["length"] / d["height"], kind_of(d["seat_y"], d["height"], d["length"])))

(OUT / "report.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# plot ---------------------------------------------------------------------------------------------------------
W, H = 1600, 1180
img = Image.new("RGB", (W, H), (250, 250, 252))
dr = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 16)
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
except OSError:
    font = big = ImageFont.load_default()
COL = {"old": (200, 70, 60), "new": (40, 110, 200)}
panels = [("rider root height (studs, 0 = swoop start)", 1, None), ("mount contact surface height (studs)", 2, None),
          ("gap: rider's seat/soles to mount's back (studs)", 3, (0, 40)), ("rider vertical speed (studs/s)", 4, None),
          ("mount pitch (deg, - = nose down)", 5, (-15, 10))]
X0, X1 = 90, W - 30
ph = (H - 90) / len(panels)
T0, T1 = 0.0, 3.0
dr.text((X0, 10), "Day 7 hero catch, old (red) vs new (blue), 60 fps model; dashed line = contact at %.2f s (unchanged)" % C["CATCH_AT"], fill=(20, 20, 30), font=big)
for k, (title, col, rng) in enumerate(panels):
    top = 50 + k * ph
    bot = top + ph - 34
    vals = [r[col] for ver in ("old", "new") for r in res[(ver, 60)][0]]
    lo, hi = (rng if rng else (min(vals), max(vals)))
    if hi - lo < 1e-6:
        hi = lo + 1
    pad = (hi - lo) * 0.06
    lo, hi = lo - pad, hi + pad
    dr.rectangle([X0, top, X1, bot], outline=(180, 180, 190))
    dr.text((X0 + 6, top + 4), title, fill=(40, 40, 50), font=font)
    for gy in range(5):
        v = lo + (hi - lo) * gy / 4
        yy = bot - (bot - top) * gy / 4
        dr.line([X0, yy, X1, yy], fill=(232, 232, 238))
        dr.text((8, yy - 9), "%.1f" % v, fill=(90, 90, 100), font=font)
    sx = lambda t: X0 + (X1 - X0) * (t - T0) / (T1 - T0)
    sy = lambda v: bot - (bot - top) * (max(lo, min(hi, v)) - lo) / (hi - lo)
    cx = sx(C["CATCH_AT"])
    for yy in range(int(top), int(bot), 8):
        dr.line([cx, yy, cx, yy + 4], fill=(60, 60, 60))
    for ver in ("old", "new"):
        rows = res[(ver, 60)][0]
        pts = [(sx(r[0]), sy(r[col])) for r in rows if T0 <= r[0] <= T1]
        dr.line(pts, fill=COL[ver], width=3)
    if k == len(panels) - 1:
        for s in range(0, 7):
            t = s * 0.5
            dr.text((sx(t) - 10, bot + 6), "%.1f s" % t, fill=(60, 60, 70), font=font)
img.save(OUT / "timeline.png")
print("wrote", OUT / "timeline.png")
