"""voxel_wings (Day 3 P4): the six buyable wing tiers as thick stepped-voxel wings made of bevelled blocks, split into
articulated Inner + Outer segments per wing (docs/DAY3_OVERNIGHT_INSTRUCTIONS.md, Priority 4).

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/voxel_wings.py -- [Id ...] [norender]

Ids: FeatherStarter PrismFeathers ThunderWings AeroJets LunarShards GalaxyWings MagmaWings SaturnWings CyberWings
HorizonWings OlympianWings AstralWings ChronoWings CanopyWings TideWings FirstLightWings (none = all sixteen).
Writes assets/models/VoxelWings/<Id>.glb, <Id>.json, <Id>.blend and qa/wings_v6/<Id>_views.png, <Id>_flex.png; after a
run that leaves every tier's hero shot in qa/wings_v6/_hero, also qa/wings_v6/tiers_back.jpg (three tiers a row).
Env VW_OUT_ROOT sends the models and QA to another root (dry run); VW_ROOT overrides the project root the script reads
from. Every build self-checks
(check()): triangles per wing pair <= PAIR_CAP, outward faces on every piece, no wing vertex inside the proxy torso.

Frame (same as the Day 2 shells, tools/wing_tiers_swap.py + tools/gates/build_wings.luau):
* Blender +X = character's left, -Y = character front, +Z up; Blender (x, y, z) -> UpperTorso space (-x, z, y).
* The Blender ORIGIN is the wing Root = build_wings ATTACH CFrame.new(0, 0.45, 0.62) in UpperTorso space (upper back,
  0.12 behind the torso's back face), so the UpperTorso centre sits at Blender (0, -0.62, -0.45).
* 1 Blender metre = 1 stud. Colour = face-corner attribute "Col" -> glTF COLOR_0, written as the sRGB value / 255 (voxlib's
  pre-encode: Roblox shows COLOR_0 as sRGB and multiplies it by MeshPart.Color). One material "vc", no textures.
* StudUV v1: one UV layer "UVMap" -> TEXCOORD_0 for the shared tiling assets/textures/StudRelief.png (2 x 2 studs per UV
  unit, UV (0, 0) = flat). Per face, in the flat canonical wing plane before wing_matrix(): basis from the longest edge,
  a centred grid of whole studs at pitch STUD_P on faces at least 0.8 pitch each way; small faces, glows and pieces
  marked flat get UV (0, 0) on every corner. The QA renders multiply the texture in; the exported material has no image.

Day 4 detail pass (qa/wings_v4): every tier has its own surface language made of overlay strips sunk into the back faces
(overlay(), trimmed to the part no higher piece covers, no hidden front cap) plus coloured bevels (`rims`): T1 gold quill
shafts and filigree bands, T2 facet edges and gem sockets, T3 vein inlays and electric edges, T4 panel seams, rivets and
vents, T5 crystal facets and rune notches, T6 star nodes, constellation lines and finer nebula pixels.

Day 5 sharpen pass (qa/wings_v5, the owner: "a little more sharpened"): longer tapers on "point" / "point2" (short root,
long tip), a 4-corner "blade" chisel, steeper "wedge" cuts; primaries narrower (0.72) and longer; smaller feather
chamfers (0.05) toned with a lighter rim ramp; narrow blades flat (no stud tile). T1 chisel coverts + gold chisel tips,
T2 needle blades with needle glow tips, T3 chisel coverts, T4 chisel coverts + flat plates, T5 narrower shards over
pointed cores, T6 longer needle rib tips. The wing scale is pinned to v4 (K_V4), so pivots and the JSON contract hold.

Day 9 natural pass (qa/wings_v6, the owner: "too sharp and dont really look natural enough"): every end is rounded
("round" = elliptic 4-facet end, "round3" = 3-facet, end length `rr` x the width), no needles or chisels. Bird anatomy
for T1-T3 and T5: rounded covert scales in two shingled rows, secondaries graded toward the wrist, six wide primaries
that overlap to the tips, every row stacked proximal-on-top like a real wing, the arm's last block rounded into the
tip. Tip colour is a rounded cap (cap_of) that sleeves the shortened feather body. T4 plates get capsule ends, T6 ribs
end in a rounded knob just past a membrane whose edge runs through every rib at the same fraction.

Day 16 (sections 7-9): three more tiers, each keeping T6's third (Mid) pair and adding its own build. T7 MagmaWings:
obsidian basalt plates split into chunks by glowing lava cracks (a Neon bar inside the rock under every crack, seen only
in the gap), Neon ember tips, lava veins on the arm. T8 SaturnWings: faceted ice-crystal feathers (frost rims, a light
facet, a glowing core, deep-blue roots for the see-through look), a gold ring band arcing across each wing, and a small
ice planet with a tilted gold ring on the back. T9 CyberWings: dark hex tech panels with violet rims, green circuit
traces ending in hex nodes, a violet-glowing Mid pair and one small hex thruster low on the back.

Day 17 (sections 10-12, docs/DAY17_SECTIONS_PETS_DESIGN.md 1.3-1.5, 1.10): three more tiers on the T7-T9 build (one long
covert row, Mid pair, span +0.4 a tier). Details now cross the shingled pieces: paint_band lays a stepped band over
whatever is highest under a polyline, sit() lays a leaf or star over several scales of one segment. T10 HorizonWings:
black-glass feathers with gold bevels and a violet sheen, one gold Neon arc per Top / Bottom wing on an ellipse round a
small black orb with a tilted gold ring (HorizonOrb, 2.7 behind the root), so the pairs read as a broken accretion ring;
an ultraviolet glass Mid pair with UV light edges. T11 OlympianWings: white eagle wings with slotted gold-tipped
fingers, a gold laurel branch across the coverts, a gold arm with a white-hot Neon bolt inlaid, an all-gold Mid pair.
T12 AstralWings: frosted teal glass with rose-gold quills on a rose-gold arm, a deep-teal covert band carrying a white
Neon constellation (the Plough on the Top pair, Cassiopeia on the small pairs), a clear-glass Mid pair with a rainbow
line down every flight feather.

Day 18 (sections 13-16, docs/DAY17_SECTIONS_PETS_DESIGN.md 1.6-1.10): four more tiers, each with its own outline in the
back view. A piece's `glow` may name a glow class instead of True: its Neon goes in a part of its own, <Segment>Glow<Class>,
coloured TIERS glow[<Class>] (T14 lanterns, T16 spectrum tips). T13 ChronoWings: every flight feather a blued-steel clock
hand with brass bevels and a brass spine (long minute and short hour hands in turn, a turquoise Neon lume in each head),
coverts as brass gear segments with teeth round their ends, a brass gear with a turquoise Neon jewel behind each shoulder
(GearL / GearR, spun about the back axis, so the wings beat round them); the Mid pair glass blades whose lower half is
glowing sand. T14 CanopyWings: a bark branch arm with a sprig, leaf feathers from a deep-green stalk to a glowing lime-gold
tip, gold Neon lanterns hanging under the top pair's trailing edge, a Mid pair of pale-gold maple-seed blades. T15
TideWings: ray fins: aqua water membranes (quad panels with a caustic net) between pearl ribs, a delta outline with a long
pointed tip, a scalloped coral frill along the trailing edge and a glowing pearl on every rib end; the Mid pair aqua glass
ribbons of water with a Neon foam line. T16 FirstLightWings: pearl crystal feathers with gold quills and gold-rimmed
facets on a gold arm, every primary a prism whose Neon tip carries one spectrum colour (violet at the wrist to red at the
tip), a white-gold Neon Mid pair of light blades and a gold halo with a Neon inner ring behind the shoulders (LightHalo,
spun about the back axis).

A wing is laid out flat in a canonical plane (u along the leading edge from the shoulder, v up, w thickness toward the
back camera; nominal leading edge 5 studs, joint at u = 2.25) as a list of pieces: convex outlines extruded to a
thickness with a chamfered back face. wing_matrix() bends that plane into the rest pose (elevation, sweep back, a
lean-back tilt so a top wing's trailing feathers sit behind the bottom wing's); the R side is the true X mirror.
Faces get one of four ramp tones from their world normal (lit tops, base, cool undersides, tier tint in the shadows),
and tucked feather roots darken toward the tint.
"""
import functools, json, math, os, shutil, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("VW_ROOT") or os.path.dirname(os.path.dirname(HERE))
OUT_ROOT = os.environ.get("VW_OUT_ROOT") or ROOT                # dry runs write models + QA elsewhere
OUT = os.path.join(OUT_ROOT, "assets", "models", "VoxelWings")
QA = os.path.join(OUT_ROOT, "qa", "wings_v6")
# v5 keeps the v4 wing scale, so every joint pivot and the attach frame stay put; the longer v5 blades only add a little
# span (fit_k() still fits a tier that has no entry here)
K_V4 = dict(FeatherStarter=0.9374, PrismFeathers=0.9836, ThunderWings=1.0578, AeroJets=1.1209, LunarShards=1.2855,
            GalaxyWings=1.2854)
PAIR_CAP = 4000                                 # triangles per wing pair (L + R, Inner + Outer + glows); 2500 without the fronts
IDS = ["FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings", "MagmaWings",
       "SaturnWings", "CyberWings", "HorizonWings", "OlympianWings", "AstralWings", "ChronoWings", "CanopyWings",
       "TideWings", "FirstLightWings"]
ATTACH = [0.0, 0.45, 0.62]                      # Root in UpperTorso space (build_wings.luau ATTACH)
UT = Vector((0.0, -0.62, -0.45))               # UpperTorso centre in Blender, relative to the Root origin
J = 2.25                                        # nominal Inner -> Outer joint along the 5-stud leading edge
KEY = Vector((0.0, 0.57, 0.82)).normalized()    # tone light: from behind and above (the camera side), X-symmetric
B = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # canonical (u, v, w) -> Blender (u, w, v)
STUD_P = 0.30                                   # StudUV v1 stud pitch (studs)
STUD_TEX = os.path.join(ROOT, "assets", "textures", "StudRelief.png")


def to_torso(p):
    return [round(-p[0], 3), round(p[2], 3), round(p[1], 3)]


# ------------------------------------------------------------------------------------------------ colour

def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(base, tint, hi=None):
    """[dark, lo, base, hi] sRGB: warm lifted highlight, shadows lean to the tier tint"""
    h = hi or tuple(min(255.0, c + (255 - c) * 0.45 + d) for c, d in zip(base, (8, 5, -3)))
    lo = mixc(tuple(c * 0.80 for c in base), tint, 0.22)
    dk = mixc(tuple(c * 0.58 for c in base), tint, 0.42)
    return [dk, lo, tuple(base), h]


def tone(r, n):
    if n.y < -0.55:                 # faces forward, the side the films see: the sun is behind it, so the full base tone
        return r[2]
    d = n.dot(KEY)
    return r[3] if d > 0.70 else r[2] if d > 0.40 else r[1] if d > -0.30 else r[0]


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def hsh(i, j, s):
    x = math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453
    return x - math.floor(x)


def vnoise(x, y, s):
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = smooth(0, 1, x - xi), smooth(0, 1, y - yi)
    a = hsh(xi, yi, s) * (1 - fx) + hsh(xi + 1, yi, s) * fx
    b = hsh(xi, yi + 1, s) * (1 - fx) + hsh(xi + 1, yi + 1, s) * fx
    return a * (1 - fy) + b * fy


# ------------------------------------------------------------------------------------------------ pieces

def P(seg, u, v, ang, L, W, T, w, shape="block", pal="arm", **kw):
    d = dict(seg=seg, u=u, v=v, ang=ang, L=L, W=W, T=T, w=w, shape=shape, pal=pal)
    d.update(kw)
    return d


def tip_of(pc, L, W, pal, shape=None, over=0.12, dw=0.05, **kw):
    """a narrower block continuing a piece past its end: the stepped feather tip"""
    a = math.radians(pc["ang"])
    s = pc["L"] - over
    return P(pc["seg"], pc["u"] + s * math.cos(a), pc["v"] + s * math.sin(a), pc["ang"], L, W, pc["T"], pc["w"] + dw,
             shape or pc["shape"], pal, **kw)


def along(pc, t, side=0.0):
    """canonical (u, v) of a point t (0..1) along a piece's centre line, `side` studs across it"""
    a = math.radians(pc["ang"])
    return (pc["u"] + t * pc["L"] * math.cos(a) - side * math.sin(a),
            pc["v"] + t * pc["L"] * math.sin(a) + side * math.cos(a))


def bar(seg, p0, p1, W, T, w, pal, shape="block", **kw):
    """block from canonical point p0 to p1"""
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    return P(seg, p0[0], p0[1], math.degrees(math.atan2(dv, du)), math.hypot(du, dv), W, T, w, shape, pal, **kw)


def piece_poly(pc):
    """canonical (u, v) outline of a piece"""
    if "quad" in pc:
        return [tuple(p) for p in pc["quad"]]
    a = math.radians(pc["ang"])
    ca, sa = math.cos(a), math.sin(a)
    return [(pc["u"] + x * ca - y * sa, pc["v"] + x * sa + y * ca)
            for x, y in pc.get("pts") or outline(pc["shape"], pc["L"], pc["W"], pc.get("rr", 0.62), pc.get("rw", 1.0))]


def inside(poly, p):
    s = 0
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
        cr = (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        if abs(cr) < 1e-12:
            continue
        if s == 0:
            s = 1 if cr > 0 else -1
        elif (cr > 0) != (s > 0):
            return False
    return True


ASKS = []                                       # [helper, args, kwargs, result] of every detail a plan has laid
REC = [True]


def again(fn):
    """front() lays the details of the back on the chest side too, so the outermost helper of each one is written down"""
    @functools.wraps(fn)
    def call(plan, *a, **kw):
        if not REC[0]:
            return fn(plan, *a, **kw)
        REC[0] = False
        try:
            r = fn(plan, *a, **kw)
        finally:
            REC[0] = True
        ASKS.append([fn, a, kw, r])
        return r
    return call


@again
def overlay(plan, host, p0, p1, W, H, pal, shape="block", whole=False, minlen=0.2, n=24, **kw):
    """detail strip from canonical p0 to p1 sunk 0.03 into the host's back face and standing H proud of it. Trimmed to
    the longest stretch no higher piece covers (so it never pokes through a feather stacked over its host); `whole`
    places it only if all of it is free. No front cap, no chamfer, flat UVs. Returns the piece or None."""
    top = host["w"] + host["T"] / 2
    covers = [piece_poly(q) for q in plan if q is not host and q.get("role") != "ov" and q["w"] + q["T"] / 2 > top + 0.004]
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dv)
    nx, ny = -dv / L, du / L
    free = []
    for i in range(n + 1):
        t = i / n
        c = (p0[0] + du * t, p0[1] + dv * t)
        pts = (c, (c[0] + nx * W / 2, c[1] + ny * W / 2), (c[0] - nx * W / 2, c[1] - ny * W / 2))
        free.append(not any(inside(poly, p) for poly in covers for p in pts))
    if whole and not all(free):
        return None
    best, i = None, 0
    while i <= n:
        if free[i]:
            j = i
            while j < n and free[j + 1]:
                j += 1
            if best is None or j - i > best[1] - best[0]:
                best = (i, j)
            i = j + 1
        else:
            i += 1
    if best is None or (best[1] - best[0]) / n * L < minlen:
        return None
    t0, t1 = best[0] / n, best[1] / n
    e = 0.03
    pc = bar(host["seg"], (p0[0] + du * t0, p0[1] + dv * t0), (p0[0] + du * t1, p0[1] + dv * t1), W, H + e,
             top - e + (H + e) / 2, pal, shape, ch=0.0, nob=True, flat=True, role="ov", **kw)
    plan.append(pc)
    return pc


def ridge(plan, host, t0, t1, side, W, H, pal, **kw):
    """overlay along the host's length from t0 to t1, `side` studs off its centre line"""
    return overlay(plan, host, along(host, t0, side), along(host, t1, side), W, H, pal, **kw)


def band(plan, host, t, W, H, pal, **kw):
    """overlay straight across the host at t, inside its back chamfer (and inside a flared host's width at t)"""
    hw = host["W"] / 2
    if host.get("rw", 1.0) < 1.0:
        r = min(host.get("rr", 0.62) * host["W"], 0.9 * host["L"])
        hw *= host["rw"] + (1 - host["rw"]) * min(1.0, t * host["L"] / max(host["L"] - r, 1e-6))
    h = hw - min(host.get("ch", 0.08), 0.3 * host["W"]) - 0.01
    return overlay(plan, host, along(host, t, -h), along(host, t, h), W, H, pal, **kw)


def stud(plan, host, t, side, S, H, pal, shape="block", **kw):
    """a small S x S overlay (rivet, gem, node) centred at t / side on the host; placed only if fully visible"""
    a = math.radians(host["ang"])
    c = along(host, t, side)
    d = (S / 2 * math.cos(a), S / 2 * math.sin(a))
    return overlay(plan, host, (c[0] - d[0], c[1] - d[1]), (c[0] + d[0], c[1] + d[1]), S, H, pal, shape, whole=True,
                   minlen=0.0, n=4, **kw)


def outline(shape, L, W, rr=0.62, rw=1.0):
    h = W / 2
    if shape == "block":
        return [(0, -h), (L, -h), (L, h), (0, h)]
    if shape in ("round", "round3"):           # v6: elliptic end rr x W long, 4 (or 3) facets: a soft feather tip
        r, m = min(rr * W, 0.9 * L), 4 if shape == "round" else 3      # rw < 1 flares it from rw x W at the root
        return [(0, -h * rw)] + [(L - r + r * math.sin(math.pi * i / m), -h * math.cos(math.pi * i / m))
                                 for i in range(m + 1)] + [(0, h * rw)]
    if shape == "point":                       # v5: longer taper, a needle tip instead of a stubby arrow
        p = min(1.4 * W, 0.55 * L)
        return [(0, -h), (L - p, -h), (L, 0), (L - p, h), (0, h)]
    if shape == "point2":                      # v5: short root taper, long tip taper (was symmetric, read as hex blobs)
        q, p = min(0.5 * W, 0.2 * L), min(1.3 * W, 0.5 * L)
        return [(0, 0), (q, -h), (L - p, -h), (L, 0), (L - p, h), (q, h)]
    if shape == "blade":                       # v5 chisel: straight +y (outer) edge to a sharp corner, slanted cut
        p = min(1.4 * W, 0.6 * L)
        return [(0, -h), (L - p, -h), (L, h), (0, h)]
    if shape == "blunt":
        q = 0.32 * W
        return [(0, -h), (L - q, -h), (L, -h + q), (L, h - q), (L - q, h), (0, h)]
    if shape == "hex":
        return [(L / 2 + L / 2 * math.cos(math.radians(a)), W / 2 * math.sin(math.radians(a))) for a in range(180, 540, 60)]
    if shape == "hex6":                        # T9 panel: a hexagon stretched along its length, 120 deg ends
        t = min(0.2887 * W, 0.45 * L)
        return [(0, 0), (t, -h), (L - t, -h), (L, 0), (L - t, h), (t, h)]
    if shape == "oct":                         # Day 18: T13 gear hub, T14 lantern, T15 pearl
        return [(L / 2 + L / 2 * math.cos(math.radians(a)), W / 2 * math.sin(math.radians(a))) for a in range(-158, 202, 45)]
    if shape == "gem":                         # Day 18: T16 prism: a short crystal termination
        p = min(0.75 * W, 0.5 * L)
        return [(0, -h), (L - p, -h), (L, 0), (L - p, h), (0, h)]
    if shape == "wedge":                       # blade with a slanted end (one long edge)
        return [(0, -h), (L, -h), (L - min(1.0 * W, 0.5 * L), h), (0, h)]   # v5: steeper chisel (was 0.55 W)
    raise ValueError(shape)


def inset(pts, d):
    n = len(pts)
    out = []
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        m = n1 + n2
        m = m.normalized() if m.length > 1e-6 else n1
        out.append(b + m * (d / max(m.dot(n1), 0.25)))
    return out


class Geo:
    def __init__(self):
        self.v, self.f, self.c, self.uv = [], [], [], []

    def tris(self):
        return sum(len(f) - 2 for f in self.f)


def newell(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))


def face_uv(pts):
    """StudUV v1 for one planar face given its canonical (pre-bend) corners: a centred grid of whole studs, or all
    (0, 0) when the face is smaller than 0.8 pitch either way"""
    n = newell(pts)
    m = len(pts)
    e1 = max(((pts[(i + 1) % m] - pts[i]) for i in range(m)), key=lambda e: e.length)
    if e1.length < 1e-9:
        return [(0.0, 0.0)] * m
    e1 = e1.normalized()
    e2 = n.cross(e1).normalized()
    a = [p.dot(e1) for p in pts]
    b = [p.dot(e2) for p in pts]
    w, h = max(a) - min(a), max(b) - min(b)
    if w < 0.8 * STUD_P or h < 0.8 * STUD_P:
        return [(0.0, 0.0)] * m
    ca, cb = (max(a) + min(a)) / 2, (max(b) + min(b)) / 2
    oa = 0.0 if max(1, round(w / STUD_P)) % 2 == 0 else 0.25
    ob = 0.0 if max(1, round(h / STUD_P)) % 2 == 0 else 0.25
    return [((x - ca) / (2 * STUD_P) + oa, (y - cb) / (2 * STUD_P) + ob) for x, y in zip(a, b)]


def slab(geo, pc, M, flip, rmp, tint, white=False):
    """one piece -> geo (world coords). Outline in piece space (x along the length, y across), extruded along w with
    a chamfer `ch` on the back (+w) face and optional `cb` on the front face. `nob` drops the front cap (overlays sunk
    into a host), `nof` the back one (front details), `_rimr` tones the chamfers with another ramp, `flat` (or a glow) gives every corner UV (0, 0)."""
    L, W, T = pc["L"], pc["W"], pc["T"]
    loc = [Vector(p) for p in pc.get("pts") or outline(pc["shape"], L, W, pc.get("rr", 0.62), pc.get("rw", 1.0))]
    a = math.radians(pc["ang"])
    ca, sa = math.cos(a), math.sin(a)
    c = min(pc.get("ch", 0.08), 0.3 * W, 0.45 * T)
    cb = min(pc.get("cb", 0.0), 0.3 * W, 0.3 * T)
    wt, wb = pc["w"] + T / 2, pc["w"] - T / 2
    rings, trans = [], []
    if cb > 0:
        rings += [(inset(loc, cb), wb), (loc, wb + cb)]
        trans.append("bev0")
    else:
        rings.append((loc, wb))
    if c > 0:
        rings += [(loc, wt - c), (inset(loc, c), wt)]
        trans += ["side", "bev1"]
    else:
        rings.append((loc, wt))
        trans.append("side")

    def cw(p, w):
        u, v = pc["u"] + p.x * ca - p.y * sa, pc["v"] + p.x * sa + p.y * ca
        return M @ Vector((u, v, w)), Vector((u, v, w)), max(0.0, min(1.0, p.x / L))

    base = len(geo.v)
    idx, tt, cv = [], [], []
    for pts, w in rings:
        row = []
        for p in pts:
            wp, cp, t = cw(p, w)
            row.append(len(geo.v))
            geo.v.append(wp)
            tt.append(t)
            cv.append(cp)
        idx.append(row)
    faces, kinds = [list(reversed(idx[0]))], ["cap0"]
    n = len(loc)
    for k in range(len(idx) - 1):
        r0, r1 = idx[k], idx[k + 1]
        for i in range(n):
            j = (i + 1) % n
            faces.append([r0[i], r0[j], r1[j], r1[i]])
            kinds.append(trans[k])
    faces.append(list(idx[-1]))
    kinds.append("cap1")
    g = pc.get("grad", 0.0)
    flat = white or pc.get("flat") or pc.get("glow")
    for f, kind in zip(faces, kinds):
        if kind == "cap0" and pc.get("nob") or kind == "cap1" and pc.get("nof"):
            continue
        if flip:
            f = list(reversed(f))
        geo.f.append(f)
        geo.uv.append([(0.0, 0.0)] * len(f) if flat else face_uv([cv[i - base] for i in f]))
        if white:
            geo.c.append([(255, 255, 255)] * len(f))
            continue
        if kind in ("bev0", "bev1") and pc.get("_rimr"):
            geo.c.append([tone(pc["_rimr"], newell([geo.v[i] for i in f]))] * len(f))
            continue
        tc = tone(rmp, newell([geo.v[i] for i in f]))
        cols = []
        for i in f:
            k = 1.0 - g * (1.0 - smooth(0.0, 0.6, tt[i - base])) if g else 1.0
            cols.append(mixc(mixc(tuple(x * 0.6 for x in tc), tint, 0.35), tc, k) if k < 1 else tc)
        geo.c.append(cols)


# ------------------------------------------------------------------------------------------------ poses

def wing_matrix(side, theta, phi, tilt, root, vflip):
    F = Matrix.Diagonal((1, -1 if vflip else 1, 1, 1))
    Rt = Matrix.Rotation(math.radians(tilt), 4, "X")
    M = (Matrix.Translation(Vector(root)) @ Matrix.Rotation(math.radians(phi), 4, "Z")
         @ Matrix.Rotation(math.radians(-theta), 4, "Y") @ B @ F @ Rt)
    if side == "R":
        M = Matrix.Diagonal((-1, 1, 1, 1)) @ M
    return M


# layer pose: elevation of the leading edge, sweep back, lean-back tilt, root (L side), v flip, size, thickness scale,
# fan = canonical angles of the first and last primary (the X: top primaries -10..+38 deg, bottom -4..-34 deg in the
# back view, so a notch opens between the pairs at the sides)
LAYERS = {
    "Top": dict(theta=52, phi=18, tilt=-16, root=(0.45, 0.10, 0.05), vflip=False, size=1.0, tk=1.0, fan=(-62, -14)),
    "Bottom": dict(theta=-58, phi=14, tilt=-4, root=(0.40, 0.14, -0.35), vflip=True, size=0.62, tk=0.85, fan=(-54, -24)),
    "Mid": dict(theta=26, phi=26, tilt=-10, root=(0.45, 0.50, -0.15), vflip=False, size=0.5, tk=0.8, fan=(-56, -20)),
}


def scale_plan(plan, k, kt):
    out = []
    for pc in plan:
        q = dict(pc)
        for key in ("u", "v", "L", "W"):
            if key in q:
                q[key] = pc[key] * k
        for key in ("quad", "pts"):
            if key in q:
                q[key] = [(x * k, y * k) for x, y in pc[key]]
        q["T"], q["w"] = pc["T"] * kt, pc["w"] * kt
        if "ch" in q:
            q["ch"] = pc["ch"] * min(1.0, 0.5 + 0.5 * k)
        out.append(q)
    return out


# ------------------------------------------------------------------------------------------------ shared rows

def arm(pal="arm", knuckle="knuckle", shape="block", w0=0.0, end="round"):
    # v6: the hand ends in a rounded block (`end`) so the leading edge runs softly into the outer primary
    # and the leading edge arcs: rising a little to the wrist, then the hand sweeps back (-2, -6, -11 deg) into the
    # outermost primary's edge instead of kinking up (was +3, +5, +7)
    return [P("Inner", -0.05, -0.38, 0, 1.0, 0.86, 0.56, 1.00 + w0, shape, pal, ch=0.11),      # shoulder cap
            P("Inner", 0.80, -0.35, 2, 1.62, 0.68, 0.50, 0.93 + w0, shape, pal, ch=0.1),
            P("Inner", J - 0.43, -0.33, 0, 0.86, 0.86, 0.62, 1.05 + w0, shape, knuckle, ch=0.12),  # wrist knuckle
            P("Outer", J - 0.05, -0.30, -2, 1.2, 0.62, 0.48, 0.87 + w0, shape, pal, ch=0.09),
            P("Outer", J + 1.05, -0.335, -6, 1.05, 0.52, 0.44, 0.84 + w0, shape, pal, ch=0.08),
            P("Outer", J + 2.0, -0.43, -11, 1.05, 0.42, 0.40, 0.81 + w0, end, pal, ch=0.08, rr=0.9)]


def oang(lay, u):
    """direction of an Outer feather rooted at u: fans from lay['fan'][0] at the wrist to [1] at the tip"""
    a0, a1 = lay["fan"]
    return a0 + (a1 - a0) * max(0.0, min(1.0, (u - J) / 2.2))


def fang(lay, u):
    return -94 + 10 * max(0.0, u / J) if u < J else oang(lay, u)


# nominal rows (u, v, L, W); a feather rooted at u < J belongs to the Inner, the rest to the Outer
# v6: fewer, wider covert scales (lesser row under the arm, greater row over the flight bases), secondaries graded
# 1.5 -> 2.4 toward the wrist, primaries wide enough (0.98) to overlap to their tips, lengths graded with the outermost
# a little shorter (a rounded wingtip, like a dove's or an eagle's hand)
COV1 = [(0.2, -0.55, 0.8, .74), (0.8, -0.55, 0.85, .74), (1.4, -0.55, 0.85, .74), (2.0, -0.55, 0.85, .72),
        (J + 0.3, -0.5, 0.8, .66), (J + 0.95, -0.48, 0.74, .6), (J + 1.6, -0.52, 0.66, .54)]
COV2 = [(0.15, -0.9, 1.2, .8), (0.75, -0.9, 1.3, .8), (1.35, -0.9, 1.4, .8), (1.95, -0.9, 1.45, .78),
        (J + 0.25, -0.82, 1.35, .72), (J + 0.9, -0.76, 1.25, .66), (J + 1.55, -0.74, 1.1, .58)]
SEC = [(0.1, -1.25, 1.5, .84), (0.62, -1.25, 1.8, .84), (1.14, -1.25, 2.1, .84), (1.66, -1.25, 2.4, .84)]
PRI = [(J + 0.1 + 0.42 * i, -1.1 + 0.07 * i, L, .98) for i, L in enumerate((3.15, 3.4, 3.6, 3.75, 3.75, 3.55))]
# the lesser row stays whole on the small wings: it alone closes the strip between the arm and the greater row
LITE = dict(cov1=(0, 1, 2, 3, 4, 5, 6), cov2=(0, 2, 3, 4, 6), sec=(0, 2, 3), pri=(0, 2, 4, 5))


def rows_of(name, tab, lay):
    return [r for i, r in enumerate(tab) if not lay["lite"] or i in LITE[name]]


def cap_of(f, pal, collar, glow=False, shape="round", grow=0.04, rr=0.62, ch=0.045):
    """v6 tip colour: a rounded cap over the end of feather f, `grow` wider and thicker than it, reaching `collar` back
    from where its round starts. f is cut back to that point (a plain block), so the cap sleeves the body's square end
    from every side and the outline stays one soft feather"""
    W = f["W"] + grow
    r = rr * W
    L = f["L"]
    u, v = along(f, (L - r - collar) / L)
    f["L"], f["shape"] = L - r, "block"
    return P(f["seg"], u, v, f["ang"], r + collar, W, f["T"] + grow, f["w"], shape, pal, glow=glow,
             ch=0.0 if glow else ch, rr=rr, uu=f.get("uu"), role="tip")          # Neon shows no bevel: save its tris


def feather_rows(o, lay):
    """the feathered layout shared by T1-T3 and T5: two covert rows, secondaries on the Inner, fanned primaries on the
    Outer. o: shapes / palette keys / length and width multipliers per row, `cap` = (pal, glow, collar) for the rounded
    tip caps (`capsec` False: primaries only), `rows` the covert rows to build. v6: every row is stacked proximal-on-top
    (the feather nearer the body lies over its outer neighbour, as on a real wing)"""
    out = []
    wl = 1.15 if lay["lite"] else 1.0           # fewer, wider feathers on the small wings
    for name, tab, T, win, wout, grad in (("cov1", COV1, 0.34, 0.64, 0.56, 0.25), ("cov2", COV2, 0.32, 0.40, 0.32, 0.45)):
        if name not in o.get("rows", ("cov1", "cov2")):
            continue
        rows = rows_of(name, tab, lay)
        cnt = {"Inner": sum(r[0] < J for r in rows), "Outer": sum(r[0] >= J for r in rows)}
        n = {"Inner": 0, "Outer": 0}
        for u, v, L, W in rows:
            seg = "Inner" if u < J else "Outer"
            pal = o.get("p" + name[-1], name) if seg == "Inner" else o.get("p" + name[-1] + "o", o.get("p" + name[-1], name))
            out.append(P(seg, u, v, fang(lay, u), L * o.get("l" + name[-1], 1), W * o.get("w" + name[-1], 1) * wl, T,
                         (win if seg == "Inner" else wout) + 0.025 * (cnt[seg] - 1 - n[seg]), o.get(name, "round3"), pal,
                         ch=0.06, grad=grad, uu=u, rr=0.55, lining=name == "cov1"))
            n[seg] += 1
    # an Inner filler feather under the wrist, aimed between the two fans: hidden at rest, it closes the wedge that opens
    # between the last secondary and the first primary when the Outer flexes up
    sec, pri = rows_of("sec", SEC, lay), rows_of("pri", PRI, lay)
    pw = o.get("pw", (1.0,) * len(PRI))         # T11: per-primary width (the eagle's slotted fingertips)
    fl = [("Inner", (J - 0.15, -1.2, 2.3, .84), -0.04, True)] + \
         [("Inner", r, 0.24 + 0.025 * (len(sec) - 1 - i), False) for i, r in enumerate(sec)] + \
         [("Outer", r[:3] + (r[3] * pw[PRI.index(r)],), 0.05 + 0.03 * (len(pri) - 1 - i), False)
          for i, r in enumerate(pri)]
    for seg, (u, v, L, W), w, filler in fl:
        pf = o.get("pf" if seg == "Inner" else "pfo", o.get("pf", "flight"))
        ang = (fang(lay, J - 0.01) + lay["fan"][0]) / 2 if filler else fang(lay, u)
        L *= o.get("lf", 1) * (o.get("lp", 1) if seg == "Outer" else 1)     # lp: primaries only (span tuning)
        shape = "round3" if filler else o.get("sec", o.get("flight", "round")) if seg == "Inner" else \
            o.get("flight", "round")             # sec: the secondaries' own end shape (T11 saves tris on them)
        f = P(seg, u, v, ang, L, W * o.get("wf", 1) * wl, 0.30, w, shape, pf, ch=0.0 if filler else 0.05, grad=0.55,
              uu=u, role="flight", filler=filler)
        out.append(f)
        if o.get("cap") and (seg == "Outer" or o.get("capsec", True)):
            tp, glow, collar = o["cap"]          # secondaries (mostly under the coverts) take the 3-facet cap; the
            out.append(cap_of(f, tp, collar, glow, o.get("capshape", "round") if seg == "Outer" else "round3",
                              ch=0.0 if filler else 0.045, grow=o.get("capgrow", 0.04)))   # filler's (seen only when the
            # hand flexes up) no bevel; capgrow 0.1 (T7) keeps a cap's faces 0.02+ off the stacked neighbour's
    return out


# ------------------------------------------------------------------------------------------------ tiers

def flights_of(plan):
    return [p for p in plan if p.get("role") == "flight" and not p.get("filler")]


@again
def ridge_best(plan, host, t0, t1, sides, W, H, pal, **kw):
    """the longest of the ridges tried at each `side` offset (the others are taken back out)"""
    best = None
    for s in sides:
        r = ridge(plan, host, t0, t1, s, W, H, pal, **kw)
        if r is None:
            continue
        if best is None or r["L"] > best["L"]:
            if best is not None:
                plan.remove(best)
            best = r
        else:
            plan.remove(r)
    return best


def plan_starter(lay):
    """T1: warm white feathers with gold quill shafts, gold filigree bands on the arm, a pearl on the wrist"""
    # v6: rounded covert scales with gold rims, white flight feathers whose rounded end is a gold-dipped cap, the gold
    # shaft set toward the exposed outer vane
    # (the hand ends in a 3-facet round here: the filler's gold cap needs those 12 tris under PAIR_CAP)
    out = arm(end="round3") + feather_rows(dict(cap=("tip", False, 0.1), lp=1.04), lay)
    a = out[:6]
    for f in flights_of(out):
        if f["seg"] == "Outer":                 # the secondaries' shafts hide under the coverts
            ridge(out, f, 0.04, 0.99, 0.14 * f["W"], 0.11, 0.05, "quill")
    band(out, a[0], 0.6, 0.13, 0.05, "quill")
    band(out, a[3], 0.42, 0.13, 0.05, "quill")
    stud(out, a[2], 0.5, 0.0, 0.32, 0.07, "pearl")
    return out


def plan_prism(lay):
    """T2: pastel prism feathers, each with a bright facet edge and a glowing rounded tip; rainbow bands on the arm, a
    glowing gem socket"""
    # v6: rounded feathers and covert scales; the glow tip is a rounded cap over the feather's end (was a needle)
    o = dict(p1="c1", p2="c2", pf="cf", cap=("tipglow", True, 0.06), lp=1.02)
    out = arm() + feather_rows(o, lay)
    a = out[:6]
    for f in flights_of(out):
        s = 0.22 * f["W"]
        if f["seg"] == "Outer":
            ridge_best(out, f, 0.05, 0.98, (s, -s), 0.1, 0.05, "facet")
    band(out, a[1], 0.3, 0.14, 0.05, "c1")
    band(out, a[1], 0.62, 0.14, 0.05, "cf")
    sock = stud(out, a[2], 0.5, 0.0, 0.5, 0.04, "socket")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.34, 0.07, "x", shape="hex", glow=True)
    return out


def plan_thunder(lay):
    """T3: storm-blue feathers with electric bevels, a lightning vein zig-zagging down every visible feather, a storm
    core at the wrist"""
    # v6: natural rounded feathers and covert scales (no barbs, no point2 blades); the zigzag lives in the veins only,
    # laid on the exposed outer vane and trimmed where a nearer feather covers it
    out = arm() + feather_rows(dict(pf="blade", lp=0.97), lay)
    for f in flights_of(out):
        zz = ((0.1, 0.26), (0.38, 0.04), (0.6, 0.28), (0.84, 0.1)) if f["seg"] == "Outer" else \
             ((0.3, 0.24), (0.58, 0.02), (0.86, 0.22))
        pts = [along(f, t, s * f["W"]) for t, s in zz]
        for p0, p1 in zip(pts, pts[1:]):
            overlay(out, f, p0, p1, 0.11, 0.06, "core", glow=True, minlen=0.12)
    stud(out, out[2], 0.5, 0.0, 0.3, 0.06, "x", glow=True)          # storm core in the wrist knuckle
    return out


def plan_aero(lay):
    lite = lay["lite"]
    out = [P("Inner", -0.05, -0.40, 0, 1.05, 0.95, 0.62, 1.02, "block", "slate", ch=0.12),      # shoulder housing
           P("Inner", 0.85, -0.34, 0, 1.6, 0.72, 0.52, 0.94, "block", "slate", ch=0.1),
           P("Inner", J - 0.45, -0.34, 0, 0.9, 0.9, 0.64, 1.07, "block", "white", ch=0.13),      # wrist block
           P("Inner", 0.05, -0.80, 0, 0.75, 0.75, 0.2, 1.36, "hex", "white", ch=0.08),          # hex core housing
           P("Inner", 0.17, -0.80, 0, 0.51, 0.51, 0.1, 1.48, "hex", "seam", glow=True, ch=0.0),  # hex core light
           P("Outer", J - 0.05, -0.30, 4, 1.3, 0.66, 0.5, 0.88, "block", "slate", ch=0.1),
           P("Outer", J + 1.15, -0.21, 6, 1.95, 0.56, 0.44, 0.85, "round", "slate", ch=0.09, rr=0.9)]
    # top blade plate along the leading edge with its seam light (REF-044's long white plate); v6: capsule ends
    tb = P("Outer", J + 0.05, 0.05, 8, 3.4, 0.62, 0.34, 1.18, "round", "white", ch=0.1, rr=0.8)
    out.append(tb)
    out.append(bar("Outer", along(tb, 0.08, -0.12), along(tb, 0.72, -0.12), 0.12, 0.06, tb["w"] + tb["T"] / 2 + 0.02,
                   "seam", glow=True, ch=0.0))
    # slate covert plates under the arm, then white flight plates; a cyan seam runs along each flight plate's upper edge
    # v6b: two broad covert plates per segment, plain (was three small ones each with a seam and a rivet), so the
    # shoulder reads calm; the small wings keep the same set (dropping some left see-through holes under the arm)
    cov_in = [(0.35, -0.62, fang(lay, 0.35), 1.15, 1.25), (1.55, -0.62, fang(lay, 1.55), 1.35, 1.3)]
    cov_out = [(J + 0.2, -0.55, fang(lay, J + 0.2), 1.3, 1.05), (J + 1.0, -0.42, fang(lay, J + 1.0), 1.3, 1.0)]
    for seg, rows, w0 in (("Inner", cov_in, 0.62), ("Outer", cov_out, 0.55)):
        for i, (u, v, a, L, W) in enumerate(rows):
            out.append(P(seg, u, v, a, L, W, 0.36, w0 + 0.03 * i, "round3", "slate2", ch=0.09, grad=0.3, role="cov",
                         rr=0.5, lining=True))
    fl_in = [(u, v, fang(lay, u), L) for u, v, L in ((0.2, -1.2, 1.3), (0.95, -1.2, 1.75), (1.7, -1.18, 2.2))]
    fl_out = [(u, v, fang(lay, u), L) for u, v, L in ((J + 0.15, -1.0, 3.1), (J + 0.72, -0.86, 3.45), (J + 1.3, -0.7, 3.65),
                                                       (J + 1.88, -0.55, 3.65), (J + 2.45, -0.4, 3.25))]
    for seg, rows, w0 in (("Inner", fl_in, 0.2), ("Outer", fl_out, 0.1)):
        for i, (u, v, a, L) in enumerate(rows):
            # v6b: every plate flares from 0.62 x its width at the root to a capsule end, so neighbours overlap out to
            # the tips and the trailing edge is one scalloped curve (the small wings keep all plates for the same reason)
            f = P(seg, u, v, a, L, 1.45 if seg == "Outer" else 1.25, 0.34, w0 + 0.035 * i, "round", "white", ch=0.06,
                  grad=0.5, role="plate", flat=True, rr=0.5, rw=0.62)
            out.append(f)
            out.append(bar(seg, along(f, 0.30, 0.3), along(f, 0.60, 0.3), 0.1, 0.05, f["w"] + f["T"] / 2 + 0.01,
                           "seam", glow=True, ch=0.0))
            ASKS.append([overlay, (f, along(f, 0.35, 0.3), along(f, 0.8, 0.3), 0.1, 0.05, "seam"), dict(glow=True), None])
    # hardware pass: a panel seam and one rivet per plate, two vents on the shoulder housing, seam lines on the arm
    for f in [p for p in out if p.get("role") == "plate"]:
        band(out, f, 0.5, 0.06, 0.03, "seamd")
        stud(out, f, 0.14, 0.0, 0.13, 0.04, "rivet")
    for t in (0.36, 0.6):
        band(out, out[0], t, 0.08, 0.04, "vent")
    ridge(out, out[1], 0.08, 0.92, 0.0, 0.06, 0.03, "seamd")
    stud(out, out[2], 0.5, 0.0, 0.34, 0.06, "slate", shape="hex")
    for t in (0.3, 0.7):
        stud(out, tb, t, 0.13, 0.12, 0.04, "rivet")
    for p in out[5:7]:
        ridge(out, p, 0.1, 0.85, 0.0, 0.06, 0.03, "seamd")
    return out


def plan_lunar(lay):
    """T5: crystal feathers on a silver frame: every feather a faceted shard with a rounded-off end under a crystal cap,
    a glowing core down its middle, big crystal covert scales with pale keels, rune notches glowing in the frame"""
    # v6: the bird-wing layout of T1-T3 in crystal (one long covert row), so the silhouette is a feathered wing; the
    # v5 floating shard lines (see-through gaps) and the crescent hook are gone, the MoonRing carries the moon
    lite = lay["lite"]
    out = [P("Inner", -0.05, -0.36, 0, 1.0, 0.8, 0.5, 1.0, "block", "silver", ch=0.11),
           P("Inner", 0.82, -0.32, 0, 1.6, 0.6, 0.44, 0.93, "block", "silver", ch=0.1),
           P("Inner", J - 0.42, -0.32, 0, 0.84, 0.8, 0.56, 1.04, "hex", "silver", ch=0.12)]
    # the hand sweeps back like arm()'s (v5 rose +6 / +10 deg and left holes over the coverts)
    if lite:                                   # small wings: the hand is two crystal scales, not a silver bar
        out += [P("Outer", J + 0.1, -0.31, -2, 1.3, 0.62, 0.4, 0.88, "round3", "shard_hi", ch=0.09, role="facet"),
                P("Outer", J + 1.3, -0.35, -8, 1.3, 0.52, 0.36, 0.86, "round3", "shard_hi", ch=0.08, rr=0.8, role="facet")]
    else:
        out += [P("Outer", J - 0.05, -0.30, -2, 1.45, 0.6, 0.42, 0.87, "block", "silver", ch=0.09),
                P("Outer", J + 1.3, -0.35, -8, 1.6, 0.5, 0.38, 0.84, "round3", "silver", ch=0.08, rr=0.9)]
    frame = list(out)
    # lp: the frame is long at this scale (K_V4), so shorter primaries keep the v5 span (13.9) under GalaxyWings'
    out += feather_rows(dict(rows=("cov1",), l1=1.5, w1=1.05, p1="shard_hi", pf="shard", flight="round3", lp=0.78,
                             cap=("shard_tip", False, 0.3), capshape="round3"), lay)
    for f in flights_of(out):                  # the light inside each crystal feather
        ridge(out, f, 0.06, 0.99, 0.0, 0.1, 0.05, "gap", glow=True)
    for p in [q for q in out if q.get("role") == "facet" or q["pal"] == "shard_hi" and q.get("role") is None]:
        ridge(out, p, 0.1, 0.9, 0.0, 0.3 * p["W"], 0.05, "facet", shape="round3")
    for p in [q for q in frame if q["pal"] == "silver"]:
        for t in ((0.3, 0.72) if p["L"] > 1.2 else (0.5,)):
            stud(out, p, t, 0.0, 0.15, 0.04, "x", glow=True)
    return out


def nebula(seed):
    def fn(u, v):
        n = vnoise(u * 0.9 + seed, v * 0.9, 3)
        n2 = vnoise(u * 2.1, v * 2.1 + seed, 7)
        if hsh(round(u * 3.1), round(v * 3.3), seed) > 0.93:
            return (255, 246, 255)                                 # star pixel
        c = mixc((58, 22, 128), (132, 52, 214), smooth(0.2, 0.5, n))
        c = mixc(c, (236, 82, 210), smooth(0.5, 0.75, n))
        return mixc(c, (82, 96, 236), 0.6 * smooth(0.55, 0.8, n2))
    return fn


def plan_galaxy(lay, seed=0.0):
    """REF-050 bat wing: heavy stepped gold arm and ribs fanning from the wrist, pixel-nebula membrane panels between
    them (the Inner panel runs from the shoulder to the lowest rib), glowing core pixels in every panel"""
    lite = lay["lite"]
    out = arm(pal="gold", knuckle="gold_hi", w0=0.08)
    inner = [r for r in rows_of("cov1", COV1, lay) if r[0] < J]
    for i, (u, v, L, W) in enumerate(inner):            # gold scale band, inner arm (v6: rounded, proximal on top)
        out.append(P("Inner", u, v, fang(lay, u), L * 0.85, W, 0.34, 0.92 + 0.02 * (len(inner) - 1 - i), "round3", "gold",
                     ch=0.08, grad=0.3, rr=0.55, lining=True))
    a0, a1 = lay["fan"]
    Ls = (4.0, 4.7, 4.8) if lite else (3.8, 4.4, 4.85, 4.95, 4.65)     # membrane radius along each rib (v6: +12 %)
    ribs = [(J + 0.12 * i, -0.45 + 0.04 * i, a0 + (a1 - a0) * i / (len(Ls) - 1), L) for i, L in enumerate(Ls)]
    # v6b: the gold ribs stop inside the membrane (0.9 of its radius, 0.7 on the small pairs) in a round knob, taper
    # less and are thicker on the small pairs, so the outline is the membrane, not a sunburst of rods
    rk, (rw0, rw1) = (0.7, (0.58, 0.52)) if lite else (0.9, (0.5, 0.44))
    for i, (u, v, a, L) in enumerate(ribs):
        R = L * rk
        r = P("Outer", u, v, a, R * 0.52, rw0, 0.62, 0.8 + 0.02 * i, "block", "gold", ch=0.1, role="rib")
        m = tip_of(r, R * 0.48 + 0.1, rw1, "gold_hi", "round", over=0.1, dw=-0.03, ch=0.06, role="rib", flat=True,
                   rr=0.55)                     # both stay above the membrane's front face (no gold on the underside)
        out += [r, m]

    def end(rb, f):
        ra = math.radians(rb[2])
        return (rb[0] + f * rb[3] * math.cos(ra), rb[1] + f * rb[3] * math.sin(ra))

    fa = math.radians(fang(lay, 0.25))
    reach = 1.7 if lite else 2.3
    inner_q = [(0.25, -0.55), (0.25 + reach * math.cos(fa), -0.55 + reach * math.sin(fa)), end(ribs[0], 1.0),
               end(ribs[0], 0.1)]               # v6b: shares the first rib's line with the next panel (no sliver)
    # membrane spokes: every rib plus a mid spoke between neighbours pushed out 3 %, so the trailing edge is an arc;
    # both halves of a rib pair share its depth and nebula, so they read as one panel
    sp = []
    for i, rb in enumerate(ribs):
        sp.append((rb, i))
        if i + 1 < len(ribs):
            nb = ribs[i + 1]
            mid = tuple((rb[k] + nb[k]) / 2 for k in range(4))
            sp.append((mid[:3] + (mid[3] * 1.03,), i))
    panels = [("Inner", inner_q, 0, (3, 5) if lite else (4, 6))]
    panels += [("Outer", [end(sp[k][0], 0.1), end(sp[k][0], 1.0), end(sp[k + 1][0], 1.0), end(sp[k + 1][0], 0.1)],
                sp[k][1] + 1, (2, 5) if lite else (2, 6)) for k in range(len(sp) - 1)]
    pans = {}
    for seg, q, j, nxy in panels:
        pn = quad_panel(seg, q, 0.26, 0.55 + 0.01 * j, nebula(seed + j * 3.7), *nxy)
        out.append(pn)
        pans.setdefault(j, pn)
    for j in range(len(ribs)):                 # glowing core pixels, one cluster per rib pair (0 = the Inner panel)
        q = inner_q if j == 0 else [end(ribs[j - 1], 0.1), end(ribs[j - 1], 1.0), end(ribs[j], 1.0), end(ribs[j], 0.1)]
        cu, cv = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        for du, dv, sz in ((0.0, 0.0, 0.36), (0.3, -0.36, 0.24)):
            out.append(P("Inner" if j == 0 else "Outer", cu + du - sz / 2, cv + dv, 0, sz, sz, 0.12, 0.72, "block",
                         "core", glow=True, ch=0.0))
    # constellation pass: star nodes on the rib joints, thin gold star lines across the nebula, violet inlay on the arm
    rib_pcs = [q for q in out if q.get("role") == "rib"]
    for r, m in zip(rib_pcs[0::2], rib_pcs[1::2]):
        stud(out, r, 0.84, 0.0, 0.26, 0.06, "x", shape="hex", glow=True)
        if not lite:
            stud(out, m, 0.55, 0.0, 0.2, 0.06, "x", shape="hex", glow=True)
    for i in range(len(ribs) - 1):
        overlay(out, pans[i + 1], end(ribs[i], 0.3 if i % 2 else 0.62), end(ribs[i + 1], 0.62 if i % 2 else 0.3), 0.09,
                0.05, "gold_hi")
    if not lite:
        for p in (out[1], out[3], out[4]):
            ridge(out, p, 0.1, 0.9, 0.0, 0.08, 0.04, "inlay")
    return out


def quad_panel(seg, corners, T, w, fn, nx=3, ny=5):
    """pixel-nebula slab over a convex quad (corners in canonical u, v: inner-a, outer-a, outer-b, inner-b)"""
    return dict(seg=seg, quad=corners, T=T, w=w, fn=fn, nx=nx, ny=ny, pal="panel")


def quad_slab(geo, pc, M, flip, rmp, tint):
    """quad_panel -> geo: sides toned, both faces split into nx x ny pixels coloured fn(u, v)"""
    q = [Vector(p) for p in pc["quad"]]
    if (q[1] - q[0]).to_3d().cross((q[3] - q[0]).to_3d()).z < 0:   # make the (u, v) corner order counter-clockwise
        q = [q[0], q[3], q[2], q[1]]
    wt, wb = pc["w"] + pc["T"] / 2, pc["w"] - pc["T"] / 2
    base = len(geo.v)
    for w in (wb, wt):
        for p in q:
            geo.v.append(M @ Vector((p.x, p.y, w)))
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append([base + i, base + j, base + 4 + j, base + 4 + i])
    for f in faces:
        f = list(reversed(f)) if flip else f
        geo.f.append(f)
        geo.uv.append([(0.0, 0.0)] * len(f))                     # nebula panels stay flat (no studs)
        geo.c.append([tone(rmp, newell([geo.v[i] for i in f]))] * len(f))
    nx, ny = pc["nx"], pc["ny"]
    for wz, back in ((wt, True), (wb, False)):
        ny = pc["ny"] if back else (pc["ny"] + 1) // 2          # larger pixels on the front, for the triangle cap
        gi = {}
        for iy in range(ny + 1):
            for ix in range(nx + 1):
                s, t = iy / ny, ix / nx
                p = (q[0] * (1 - s) + q[1] * s) * (1 - t) + (q[3] * (1 - s) + q[2] * s) * t
                gi[(ix, iy)] = len(geo.v)
                geo.v.append(M @ Vector((p.x, p.y, wz)))
        for iy in range(ny):
            for ix in range(nx):
                f = [gi[(ix, iy)], gi[(ix, iy + 1)], gi[(ix + 1, iy + 1)], gi[(ix + 1, iy)]]
                s, t = (iy + .5) / ny, (ix + .5) / nx
                p = (q[0] * (1 - s) + q[1] * s) * (1 - t) + (q[3] * (1 - s) + q[2] * s) * t
                col = pc["fn"](p.x, p.y)
                f = list(reversed(f)) if flip == back else f
                geo.f.append(f)
                geo.uv.append([(0.0, 0.0)] * 4)
                geo.c.append([col] * 4)


def cracked(out, f, cuts, gap=0.08, sl=0.2):
    """T7: swap the plain block f for basalt chunks split at the length fractions `cuts` (each crack slanted sl x W, the
    slant alternating), with a lava glow bar inside the rock under every crack, so the lava shows only in the gap. The
    bar fills 0.9 of the thickness: its top sits just under the rock face, above the next feather stacked 0.03 below"""
    L, W, h = f["L"], f["W"], f["W"] / 2
    cr = [(c * L, sl * W * (1 if i % 2 else -1)) for i, c in enumerate(cuts)]
    ends = [(0.0, 0.0, 0.0)] + [(x, d, gap / 2) for x, d in cr] + [(L, 0.0, 0.0)]
    out.remove(f)
    for (x0, d0, g0), (x1, d1, g1) in zip(ends, ends[1:]):
        out.append(dict(f, pts=[(x0 - d0 + g0, -h), (x1 - d1 - g1, -h), (x1 + d1 - g1, h), (x0 + d0 + g0, h)]))
    for x, d in cr:
        out.append(bar(f["seg"], along(f, (x - d) / L, -h + 0.03), along(f, (x + d) / L, h - 0.03), gap + 0.12,
                       0.9 * f["T"], f["w"], "x", glow=True, ch=0.0))


def plan_magma(lay):
    """T7: obsidian basalt: a heavy rock arm and rock covert scales, every flight plate split into basalt chunks by
    glowing lava cracks and dipped in a glowing ember tip, zig-zag lava veins down the arm and across the coverts, a
    magma core in the wrist"""
    lite = lay["lite"]
    out = arm(pal="rock", knuckle="rock_hi", end="round3") + feather_rows(
        dict(rows=("cov1",), l1=1.4, w1=1.05, p1="rock2", pf="plate", cap=("x", True, 0.08), capshape="round3",
             capgrow=0.1), lay)
    a = out[:6]
    for f in flights_of(out):
        if f["seg"] == "Outer":                 # secondaries stay whole: the coverts hide most of them
            cracked(out, f, (0.5,) if lite else (0.34, 0.66))
    for p in (a[1], a[3]):
        pts = [along(p, t, s * p["W"]) for t, s in ((0.08, 0.18), (0.5, -0.16), (0.92, 0.14))]
        for p0, p1 in zip(pts, pts[1:]):
            overlay(out, p, p0, p1, 0.09, 0.05, "x", glow=True, minlen=0.1)
    for c in [] if lite else [q for q in out if q["pal"] == "rock2"][::3]:     # a crack across every third covert
        overlay(out, c, along(c, 0.2, 0.22 * c["W"]), along(c, 0.8, -0.12 * c["W"]), 0.08, 0.05, "x", glow=True,
                minlen=0.12)
    stud(out, a[2], 0.5, 0.0, 0.34, 0.07, "x", shape="hex", glow=True)
    return out


def chain_band(out, fs, t, W, H, pal):
    """T8 ring band: one strip per feather (fs ordered proximal to distal) along the line through the feathers' points at
    t, from just proximal of its centre line to the edge of its open vane, so the visible pieces join into one arc"""
    qs = [along(f, t) for f in fs]
    for i, f in enumerate(fs):
        a = math.radians(f["ang"])
        n = (-math.sin(a), math.cos(a))
        j0, j1 = (i, i + 1) if i + 1 < len(fs) else (i - 1, i)
        e = (qs[j1][0] - qs[j0][0], qs[j1][1] - qs[j0][1])
        en = e[0] * n[0] + e[1] * n[1]
        if en < 0.05:
            continue
        s0, s1 = -0.15 / en, (f["W"] / 2 - 0.04) / en
        q = qs[i]
        overlay(out, f, (q[0] + s0 * e[0], q[1] + s0 * e[1]), (q[0] + s1 * e[0], q[1] + s1 * e[1]), W, H, pal, minlen=0.1)


def plan_saturn(lay):
    """T8: faceted ice-crystal feathers (frost rims, cut-corner ends, deep-blue roots so the crystal reads see-through,
    a glowing core on the open vane), a gold ring band arcing across every wing, gold collars on the arm and a gold-set
    ice gem at the wrist"""
    o = dict(cov1="blunt", cov2="blunt", p1="frost", p2="frost2", pf="ice", flight="blunt")
    if lay["lite"]:
        o.update(rows=("cov1",), l1=1.4, w1=1.05)
    out = arm(pal="ice_arm", knuckle="gold", end="blunt") + feather_rows(o, lay)
    a = out[:6]
    fs = flights_of(out)
    for f in fs:
        s = 0.26 * f["W"]
        ridge_best(out, f, 0.12, 0.96, (s, -s), 0.09, 0.05, "x", glow=True)
    chain_band(out, fs, 0.58, 0.24, 0.07, "gold")
    for p in (a[0], a[3]):
        band(out, p, 0.5, 0.16, 0.06, "gold")
    sock = stud(out, a[2], 0.5, 0.0, 0.5, 0.04, "gold_hi")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.34, 0.07, "x", shape="hex", glow=True)
    return out


def plan_cyber(lay):
    """T9: dark hex tech panels with violet rims (hex covert tiles, long hex flight panels), a green circuit trace down the
    open vane of every panel with a 45 degree jog and a hex node at its end, circuit lines along the spar, a hex reactor in
    the wrist"""
    out = arm(pal="hull", knuckle="hull2", end="hex6") + feather_rows(
        dict(rows=("cov1",), l1=1.4, w1=1.05, cov1="hex6", p1="hull2", pf="hull", flight="hex6"), lay)
    a = out[:6]
    for f in flights_of(out):
        W = f["W"]
        y0, y1 = 0.3 * W, 0.12 * W
        if f["seg"] == "Outer":
            tj = 0.48 + (y0 - y1) / f["L"]
            pts = [along(f, 0.1, y0), along(f, 0.48, y0), along(f, tj, y1), along(f, 0.84, y1)]
        else:
            pts, y1 = [along(f, 0.3, y0), along(f, 0.84, y0)], y0
        for p0, p1 in zip(pts, pts[1:]):
            overlay(out, f, p0, p1, 0.07, 0.05, "x", glow=True, minlen=0.08)
        stud(out, f, 0.88, y1, 0.18, 0.06, "x", glow=True)
    for p in (a[1], a[3], a[4]):
        ridge(out, p, 0.06, 0.94, 0.0, 0.06, 0.04, "x", glow=True)
    sock = stud(out, a[2], 0.5, 0.0, 0.5, 0.04, "trim", shape="hex")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.3, 0.07, "x", shape="hex", glow=True)
    return out


def build_saturn(cfg, rmps, geos):
    """T8: a small voxel ice planet on the back with a tilted ring round it, an ice band outside a gold band, ice crystals
    glowing on the ring; welded, no Spin (a tilted ring turned about the back axis would wobble)"""
    c = Vector((0.0, 2.5, 0.0))                  # behind the upper back, clear of every wing at rest (BVH-checked)
    g, gg = Geo(), Geo()
    for sz in ((0.61, 0.61, 0.36), (0.56, 0.36, 0.65), (0.36, 0.56, 0.6)):   # three crossed blocks, no shared face plane
        box_piece(g, c, sz, rmps["orb"], cfg["tint"], ch=0.08)
    tilt, roll = math.radians(24), math.radians(-16)
    Rr = Matrix.Rotation(roll, 3, "Y")
    e1, e2 = Rr @ Vector((1, 0, 0)), Rr @ Vector((0, math.cos(tilt), -math.sin(tilt)))
    nrm = e1.cross(e2)
    n = 12
    for R, Wd, T0, pal, off in ((0.78, 0.2, 0.08, "frost", 0.0), (0.58, 0.17, 0.1, "gold", 0.5)):
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            rad = e1 * math.cos(a) + e2 * math.sin(a)
            tan = -e1 * math.sin(a) + e2 * math.cos(a)
            rot = Matrix((tan, rad, nrm)).transposed().to_4x4()
            # alternate thickness: neighbours overlap a little, so their faces must not share a plane
            box_piece(g, c + rad * R, (2 * math.pi * R / n * 1.03, Wd, T0 + 0.035 * (i % 2)), rmps[pal], cfg["tint"], rot,
                      ch=0.0)
            if pal == "frost" and i % 3 == 1:
                box_piece(gg, c + rad * R + nrm * 0.06, (0.22, 0.17, 0.14), None, None, rot, ch=0.0, white=True)
    geos["SaturnRing"] = (g, c, None, "extra")
    geos["SaturnRingGlow"] = (gg, c, "SaturnRing", "glow")
    return {}


def build_cyber_thruster(cfg, rmps, geos):
    """T9: one small hex thruster low on the back between the bottom wings, nozzle down and a little back (the hex axis
    is the exhaust line); the JSON's exhaust_dir_torso lets the swap tool aim its Thrust emitter"""
    rot = Matrix.Rotation(math.radians(208), 4, "X")            # local Z (the hex axis) -> down, 28 deg back
    d = (rot @ Vector((0, 0, 1, 0))).to_3d().normalized()
    c = Vector((0.0, 0.4, -1.25))                # on the small of the back, between the Mid pair's hanging coverts
    g, gg = Geo(), Geo()                         # (clear of every wing at rest, BVH-checked)
    box_piece(g, c, (0.85, 0.85, 0.68), rmps["hull"], cfg["tint"], rot, ch=0.1, shape="hex")          # housing
    box_piece(g, c + d * 0.32, (0.97, 0.97, 0.14), rmps["trim"], cfg["tint"], rot, ch=0.03, shape="hex")  # violet collar
    box_piece(g, c + d * 0.48, (0.68, 0.68, 0.27), rmps["hull2"], cfg["tint"], rot, ch=0.05, shape="hex")  # nozzle
    box_piece(gg, c + d * 0.62, (0.51, 0.51, 0.05), None, None, rot, ch=0.0, white=True, shape="hex")    # exhaust light
    geos["Thruster1"] = (g, c, None, "extra")
    geos["Thruster1Glow"] = (gg, c, "Thruster1", "glow")
    return {"Thruster1": [round(v, 3) for v in to_torso(d)]}


# Day 17 (tiers 10-12): lines and studs painted across several pieces (each stretch on the highest piece under it)

def topmost(plan, p):
    """the highest piece (overlays and nebula quads aside) whose outline holds canonical point p"""
    best, bt = None, -1e9
    for q in plan:
        if q.get("role") != "ov" and "quad" not in q and q["w"] + q["T"] / 2 > bt and inside(piece_poly(q), p):
            best, bt = q, q["w"] + q["T"] / 2
    return best


@again
def paint_line(plan, pts, W, H, pal, step=0.05, minlen=0.06, **kw):
    """overlay polyline across whatever pieces it runs over: every stretch goes on the highest piece there, only where
    the line's whole width lies inside that piece's outline (no strip hangs past an edge), so one line can cross the
    shingled coverts and stay stepped onto each"""
    for a, b in zip(pts, pts[1:]):
        du, dv = b[0] - a[0], b[1] - a[1]
        L = math.hypot(du, dv)
        if L < 1e-6:
            continue
        nx, ny = -dv / L * W / 2, du / L * W / 2
        n = max(1, math.ceil(L / step))
        cs = [(a[0] + du * i / n, a[1] + dv * i / n) for i in range(n + 1)]
        hs = []
        for c in cs:
            h = topmost(plan, c)
            if h is not None:
                poly = piece_poly(h)
                if not (inside(poly, (c[0] + nx, c[1] + ny)) and inside(poly, (c[0] - nx, c[1] - ny))):
                    h = None
            hs.append(h)
        i = 0
        while i <= n:
            j = i
            while j < n and hs[j + 1] is hs[i]:
                j += 1
            if hs[i] is not None and (j - i) / n * L >= minlen:
                overlay(plan, hs[i], cs[i], cs[j], W, H, pal, minlen=minlen, **kw)
            i = j + 1


@again
def paint_stud(plan, c, S, H, pal, ang=0.0, L=None, shape="block", tries=((0, 0), (0.08, 0), (-0.08, 0), (0, 0.08),
                                                                            (0, -0.08), (0.12, 0.1), (-0.12, -0.1)), **kw):
    """an S wide (L long) overlay at canonical point c (angle ang) on the highest piece there, wholly on it and
    uncovered; nudged up to 0.16 if it lands on an edge. Returns the piece or None"""
    L = L or S
    a = math.radians(ang)
    d, s = (L / 2 * math.cos(a), L / 2 * math.sin(a)), (-S / 2 * math.sin(a), S / 2 * math.cos(a))
    for du, dv in tries:
        q = (c[0] + du, c[1] + dv)
        h = topmost(plan, q)
        if h is None:
            continue
        poly = piece_poly(h)
        p0, p1 = (q[0] - d[0], q[1] - d[1]), (q[0] + d[0], q[1] + d[1])
        if all(inside(poly, e) for e in (p0, p1, (q[0] + s[0], q[1] + s[1]), (q[0] - s[0], q[1] - s[1]))):
            r = overlay(plan, h, p0, p1, S, H, pal, shape, whole=True, minlen=0.0, n=4, **kw)
            if r:
                return r
    return None


@again
def paint_band(plan, pts, W, H, pal, step=0.05, chunk=10 ** 6, lev=0.06, **kw):
    """a continuous stepped band along the polyline over every piece it crosses (gaps only where the wing has none):
    each chunk (up to `chunk` steps: short ones follow a curve; ending at every corner of pts) sits 0.03 into the highest top under its centre line
    and both edges, so nothing pokes through it; a new chunk starts where the segment (Inner / Outer) under it changes
    or the surface steps by more than `lev`, so the band hugs the shingles instead of bridging over a lower piece"""
    cs, brk = [], set()
    for a, b in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        brk.add(len(cs))
        cs += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    cs.append(tuple(pts[-1]))
    info = []
    for i, c in enumerate(cs):
        h = topmost(plan, c)
        if h is None:
            info.append(None)
            continue
        p, q = cs[max(i - 1, 0)], cs[min(i + 1, len(cs) - 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
        nx, ny = -(q[1] - p[1]) / d * W / 2, (q[0] - p[0]) / d * W / 2
        hs = [h, topmost(plan, (c[0] + nx, c[1] + ny)), topmost(plan, (c[0] - nx, c[1] - ny))]
        info.append((h["seg"], max(x["w"] + x["T"] / 2 for x in hs if x)))
    i, e = 0, 0.03

    def joins(k, seg, t0):
        return k < len(cs) and info[k] is not None and info[k][0] == seg and abs(info[k][1] - t0) <= lev
    while i < len(cs):
        if info[i] is None:
            i += 1
            continue
        (seg, t0), j = info[i], i
        while joins(j + 1, seg, t0) and j - i < chunk and (j == i or j not in brk):
            j += 1
        if j > i:
            top = max(info[k][1] for k in range(i, j + 1))
            plan.append(bar(seg, cs[i], cs[j], W, H + e, top - e + (H + e) / 2, pal, ch=0.0, nob=True, flat=True,
                            role="ov", **kw))
        i = j if j > i and joins(j + 1, seg, t0) else j + 1


@again
def sit(plan, c, L, W, ang, H, pal, shape="block", hosts=None, **kw):
    """an L x W overlay at canonical point c (angle ang) laid over the shingled pieces under its footprint, sunk 0.03
    into the highest of them; placed only if every footprint point lies on a piece (of `hosts`, if given) of one
    segment, none of them more than 0.06 below the highest (no bridging). Returns the piece or None"""
    a = math.radians(ang)
    ex, ey = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    tops, segs = [], set()
    for x in (-0.5, -0.25, 0.0, 0.25, 0.5):
        for y in (-0.5, 0.0, 0.5):
            y *= 1.0 - abs(x) if shape != "block" else 1.0           # pointed shapes narrow toward their ends
            h = topmost(plan, (c[0] + ex[0] * x * L + ey[0] * y * W, c[1] + ex[1] * x * L + ey[1] * y * W))
            if h is None or hosts is not None and not any(h is q for q in hosts):
                return None
            tops.append(h["w"] + h["T"] / 2)
            segs.add(h["seg"])
    if len(segs) > 1 or max(tops) - min(tops) > 0.06:
        return None
    t, e = max(tops), 0.03
    pc = bar(segs.pop(), (c[0] - ex[0] * L / 2, c[1] - ex[1] * L / 2), (c[0] + ex[0] * L / 2, c[1] + ex[1] * L / 2), W,
             H + e, t - e + (H + e) / 2, pal, shape, ch=0.0, nob=True, flat=True, role="ov", **kw)
    plan.append(pc)
    return pc


def edge_t(f, back=0.0):
    """fraction along feather f where its rounded end starts (`back` studs before it)"""
    r = min(f.get("rr", 0.62) * f["W"], 0.9 * f["L"]) if f["shape"] in ("round", "round3") else 0.0
    return max(0.1, (f["L"] - r - back) / f["L"])


# T10 accretion ring: an ellipse round the black orb in the back view (Blender x, z), radii in studs
# c: the orb, 2.7 behind the root keeps its ring 0.1+ off every wing at rest (BVH-checked; 2.3 touched the Top Inners)
HZ_RING = dict(c=(0.0, 2.7, 0.1), a=5.6, b=5.2, b2=4.3)       # b2: the lower half, flatter (as a lensed disc)


def plan_horizon(lay):
    """T10: black-glass feathers (gold bevels = the thin gold light edge, a violet sheen streak on the open vane); each
    Top and Bottom wing carries one arc of the gold Neon accretion ring (the ellipse HZ_RING round the black orb,
    solved in this wing's own plane so the four arcs line up in the back view as one broken ring); the Mid pair is
    ultraviolet glass with an ultraviolet light line down the open edge of every flight feather, and no arc"""
    mid = lay["layer"] == "Mid"
    g, g2 = ("uv", "uv2") if mid else ("glass", "glass2")
    out = arm(pal=g2, knuckle="gold", end="round3") + feather_rows(
        dict(rows=("cov1",), l1=1.4, w1=1.05, p1=g2, pf=g), lay)
    a = out[:6]
    for f in flights_of(out):
        if mid:
            ridge(out, f, 0.1, edge_t(f), f["W"] / 2 - 0.08, 0.06, 0.04, "x", glow=True, minlen=0.15)
        else:
            ridge(out, f, 0.14, 0.66, 0.16 * f["W"], 0.1, 0.03, "sheen", minlen=0.15)
    sock = stud(out, a[2], 0.5, 0.0, 0.42, 0.05, g)               # a small black hole set in the gold knuckle
    if sock:
        stud(out, sock, 0.5, 0.0, 0.2, 0.08, "x", shape="hex", glow=True)
    if not mid:
        ks, tk = lay["ks"], lay["tk"]
        M = wing_matrix("L", lay["theta"], lay["phi"], lay["tilt"], lay["root"], lay["vflip"])

        def xz(u, v):
            p = M @ Vector((u * ks, v * ks, 0.6 * tk))
            return Vector((p.x, p.z))
        o0 = xz(0, 0)
        eu, ev = xz(1, 0) - o0, xz(0, 1) - o0
        det = eu.x * ev.y - eu.y * ev.x
        pts = []
        for i in range(91):                    # the outer half of the ellipse (this wing's side), canonical (u, v)
            ph = math.radians(-90 + 2 * i)
            b = HZ_RING["b"] if ph > 0 else HZ_RING["b2"]
            d = Vector((HZ_RING["a"] * math.cos(ph), HZ_RING["c"][2] + b * math.sin(ph))) - o0
            pts.append(((d.x * ev.y - d.y * ev.x) / det, (eu.x * d.y - eu.y * d.x) / det))
        paint_band(out, pts, 0.24, 0.08, "x", glow=True, chunk=4)
    return out


def build_horizon(cfg, rmps, geos):
    """T10: a small black orb at the wing root (the black hole the wings' arcs ring) with a tilted gold Neon ring round
    it; welded, no Spin (a tilted ring turned about the back axis would wobble)"""
    c = Vector(HZ_RING["c"])
    g, gg = Geo(), Geo()
    for sz in ((0.84, 0.84, 0.5), (0.77, 0.5, 0.88), (0.5, 0.77, 0.84)):     # three crossed blocks, no shared face plane
        box_piece(g, c, sz, rmps["orb"], cfg["tint"], ch=0.09)
    tilt, roll = math.radians(20), math.radians(-14)
    Rr = Matrix.Rotation(roll, 3, "Y")
    e1, e2 = Rr @ Vector((1, 0, 0)), Rr @ Vector((0, math.cos(tilt), -math.sin(tilt)))
    nrm = e1.cross(e2)
    n, R = 16, 0.92
    for i in range(n):
        a = 2 * math.pi * i / n
        rad = e1 * math.cos(a) + e2 * math.sin(a)
        tan = -e1 * math.sin(a) + e2 * math.cos(a)
        rot = Matrix((tan, rad, nrm)).transposed().to_4x4()
        box_piece(gg, c + rad * R, (2 * math.pi * R / n * 1.03, 0.2, 0.07 + 0.02 * (i % 2)), None, None, rot, ch=0.0,
                  white=True)
    geos["HorizonOrb"] = (g, c, None, "extra")
    geos["HorizonOrbGlow"] = (gg, c, "HorizonOrb", "glow")
    return {}


def laurel(out, pts, covs, leaf, H, pal, node=0.4):
    """T11: a laurel branch across the covert row: a stem band along the canonical polyline pts and, every `node` along
    it, a pair of pointed leaves springing from the stem 36 deg either side of it toward the wingtip, each laid over the
    covert scales under it (sit); a leaf that would reach past the coverts (the arm, a gap, the hand joint) is left out"""
    paint_band(out, pts, 0.08, H * 0.8, pal, lev=0.03)
    L, W = leaf
    segs = [(a, b, math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(pts, pts[1:])]
    x = node / 2
    while x < sum(sg[2] for sg in segs):
        acc = 0.0
        for a, b, sl in segs:
            if acc + sl >= x:
                t = (x - acc) / sl
                c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                break
            acc += sl
        for sd in (1, -1):
            la = math.radians(ang + 36 * sd)
            sit(out, (c[0] + (L / 2 + 0.02) * math.cos(la), c[1] + (L / 2 + 0.02) * math.sin(la)), L, W, ang + 36 * sd,
                H, pal, "point2", hosts=covs)
        x += node


def plan_olympian(lay):
    """T11: broad white eagle wings: the bird rows of T1-T3 with longer primaries whose outer ones narrow into slotted
    fingers with gold-dipped ends, a gold laurel branch across the coverts, a gold arm with a white-hot lightning bolt
    inlaid down it in Neon; the Mid pair all gold"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    o = dict(p1="gold2", p2="gold2", pf="gold", cap=("gold_hi", False, 0.12)) if mid else \
        dict(p1="marble", p2="marble2", pf="plume", cap=("gold", False, 0.12))
    # one long covert row (as T7-T9) leaves the tris for the laurel: a branch of paired leaves needs ~14 leaves to read
    o.update(capsec=False, lp=1.1, pw=(1.0, 1.0, 0.92, 0.8, 0.7, 0.64), flight="round", sec="round3", capshape="round3",
             rows=("cov1",), l1=1.4, w1=1.05)
    # a gold leading edge with the bolt inlaid white-hot sets the pair apart from T1's white arm and gold caps
    out = arm(pal="gold2" if mid else "gold", knuckle="gold_hi", end="round3") + feather_rows(o, lay)
    if not mid:
        laurel(out, ((0.1, -1.12), (1.2, -1.16), (2.0, -1.1), (2.7, -1.0), (3.4, -0.86), (4.15, -0.66)),
               [q for q in out if q["pal"] == "marble"], (0.5, 0.2), 0.06, "leaf")
    # a lightning glyph: long forward strokes joined by short back-steps (each Z kink stays inside the arm's width)
    bolt = [(0.05, -0.2), (1.15, -0.52), (1.0, -0.24), (2.35, -0.5), (2.2, -0.2), (3.55, -0.47), (3.4, -0.25),
            (4.95, -0.5)]
    paint_band(out, bolt, 0.13, 0.07, "x", glow=True)
    return out


def plan_astral(lay):
    """T12: frosted teal glass feathers (white frost bevels, deep-teal roots) with rose-gold quills on a rose-gold arm;
    one constellation drawn across the coverts of each wing in white Neon (thin lines, star nodes): the Plough on the
    Top pair, Cassiopeia's W on the small pairs; the Mid pair clear glass with a rainbow line down the open edge of every
    flight feather (red at the shoulder to violet at the tip)"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    o = dict(p1="clear2" if mid else "teal2", pf="clear" if mid else "teal", rows=("cov1",), l1=1.4, w1=1.05)
    out = arm(pal="rose", knuckle="rose_hi", end="round3") + feather_rows(o, lay)
    a = out[:6]
    fs = sorted(flights_of(out), key=lambda f: f["uu"])
    for i, f in enumerate(fs):
        if mid:
            ridge(out, f, 0.12, edge_t(f), f["W"] / 2 - 0.09, 0.1, 0.05, "rb%d" % round(5 * i / (len(fs) - 1)),
                  minlen=0.15)
        else:
            ridge(out, f, 0.06, edge_t(f, 0.05), 0.08 * f["W"], 0.09, 0.05, "rose_hi", minlen=0.15)
    if lite:                                   # Cassiopeia
        stars = [(0.35, -0.95), (1.0, -1.4), (1.7, -1.0), (2.45, -1.45), (3.2, -0.95)]
        lines = [(0, 1), (1, 2), (2, 3), (3, 4)]
    else:                                      # the Plough: handle from the shoulder, bowl toward the wrist
        stars = [(0.3, -1.0), (0.9, -1.28), (1.5, -1.15), (2.05, -1.3), (2.2, -1.75), (3.0, -1.6), (2.9, -1.1)]
        lines = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]
    for i, j in lines:
        paint_band(out, [stars[i], stars[j]], 0.09, 0.05, "x", glow=True)
    for k, s in enumerate(stars):
        S = 0.36 if k in (0, 3) else 0.28
        for du, dv in ((0, 0), (0.06, 0), (-0.06, 0), (0, 0.06), (0, -0.06)):
            if sit(out, (s[0] + du, s[1] + dv), S, S, 0.0, 0.09, "x", shape="hex", glow=True):
                break
    sock = stud(out, a[2], 0.5, 0.0, 0.46, 0.04, "rose")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.26, 0.08, "x", shape="hex", glow=True)
    return out


# Day 18 (tiers 13-16): every tier its own outline in the back view

def plumb(lay):
    """the canonical (u, v) direction that hangs straight down in the world with the wing at rest"""
    M = wing_matrix("L", lay["theta"], lay["phi"], lay["tilt"], lay["root"], lay["vflip"]).to_3x3()
    d = M.inverted() @ Vector((0.0, 0.0, -1.0))
    n = math.hypot(d.x, d.y)
    return d.x / n, d.y / n


def shoulder_pivot(cfg):
    """the L Top Inner pivot (Blender) at this tier's fitted scale"""
    lp = dict(LAYERS["Top"], **cfg.get("layers", {}).get("Top", {}))
    M = wing_matrix("L", lp["theta"], lp["phi"], lp["tilt"], lp["root"], lp["vflip"])
    return M @ Vector((0.0, -0.36 * fit_k(cfg) * lp["size"], 0.6 * lp["tk"]))


def pri_index(f):
    """which PRI row an Outer flight feather came from"""
    return round((f["uu"] - J - 0.1) / 0.42)


# T13 primaries: long minute hands and short hour hands in turn (the lite wings keep rows 0, 2, 4, 5 of PRI)
CH_PRI = (3.3, 2.5, 3.7, 2.8, 3.9, 3.1)
CH_PRI_LITE = (3.4, 2.6, 3.8, 3.0)
CH_GEAR = dict(x=0.8, y=1.8)                   # T13 shoulder gears: centre x off the spine, y behind the back


def gear_teeth(out, c, Lt=0.24, Wt=0.2, dT=0.1):
    """T13: a tooth standing out of each facet of covert c's 3-facet end, dT thinner than c, so the half inside c and
    under its stacked neighbours stays hidden"""
    pts = outline(c["shape"], c["L"], c["W"], c.get("rr", 0.62))
    a = math.radians(c["ang"])
    ca, sa = math.cos(a), math.sin(a)
    for (x0, y0), (x1, y1) in zip(pts[1:4], pts[2:5]):          # round3: points 1..4 run round the end
        el = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / el, -(x1 - x0) / el                 # outward normal (the outline runs counter-clockwise)
        rx, ry = (x0 + x1) / 2 - nx * 0.08, (y0 + y1) / 2 - ny * 0.08
        out.append(P(c["seg"], c["u"] + rx * ca - ry * sa, c["v"] + rx * sa + ry * ca, c["ang"] + math.degrees(
            math.atan2(ny, nx)), Lt, Wt, c["T"] - dT, c["w"], "block", c["pal"], ch=0.0, role="tooth"))


def clock_hand(out, seg, u, v, ang, L, W, w, pal):
    """T13: a clock hand: a narrow shaft, a lozenge head over its outer half, a brass spine down the shaft and a Neon
    lume inlay in the head (the shaft 0.2 thick, the head 0.32, so hands stacked 0.03 apart never share a face plane)"""
    sh = P(seg, u, v, ang, 0.62 * L, 0.34 * W, 0.2, w, "block", pal, ch=0.0, grad=0.5, role="flight", uu=u)
    hu, hv = along(sh, 0.74)
    hd = P(seg, hu, hv, ang, L - 0.74 * 0.62 * L, W, 0.32, w, "point2", pal, ch=0.06, role="flight", uu=u)
    out += [sh, hd]
    ridge(out, sh, 0.03, 0.99, 0.0, 0.1, 0.05, "spine", minlen=0.1)
    overlay(out, hd, along(hd, 0.26), along(hd, 0.66), 0.36 * W, 0.05, "x", "point2", glow=True, minlen=0.1)
    return sh, hd


def plan_chrono(lay):
    """T13: clockwork: a brass arm; coverts as overlapping bronze gear segments (3-facet scales with a tooth on every
    facet of the end); every flight feather a blued-steel clock hand with brass bevels and a brass spine (sword hands on
    the Inner, primaries long and short in turn with a turquoise Neon lume in the head); the Mid pair glass blades whose
    lower half (the tip end, where sand settles) is glowing sand. The shoulder gears are the extra (build_chrono_gears)"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    wl = 1.15 if lite else 1.0
    out = arm(pal="brass", knuckle="brass_hi", end="round3")
    a = out[:6]
    covs = rows_of("cov1", COV1, lay)
    cnt = {"Inner": sum(r[0] < J for r in covs), "Outer": sum(r[0] >= J for r in covs)}
    n = {"Inner": 0, "Outer": 0}
    for u, v, L, W in covs:
        seg = "Inner" if u < J else "Outer"
        c = P(seg, u, v, fang(lay, u), L * 1.4, W * 1.05 * wl, 0.34, (0.64 if seg == "Inner" else 0.56) + 0.025 * (
            cnt[seg] - 1 - n[seg]), "round3", "bronze", ch=0.06, grad=0.25, uu=u, rr=0.55)
        n[seg] += 1
        out.append(c)
        gear_teeth(out, c)
    sec, pri = rows_of("sec", SEC, lay), rows_of("pri", PRI, lay)
    for i, (u, v, L, W) in enumerate(sec):
        w = 0.24 + 0.03 * (len(sec) - 1 - i)
        if mid:
            f = P("Inner", u, v, fang(lay, u), L, 0.62 * wl, 0.28, w, "point", "glass", ch=0.05, role="flight", uu=u)
            out.append(f)
            overlay(out, f, along(f, 0.45), along(f, 0.93), 0.6 * f["W"], 0.05, "x", "point", glow=True, minlen=0.1)
        else:
            f = P("Inner", u, v, fang(lay, u), L, 0.44 * wl, 0.28, w, "point", "steel", ch=0.05, grad=0.5,
                  role="flight", uu=u)
            out.append(f)
            ridge(out, f, 0.04, 0.9, 0.0, 0.1, 0.05, "spine", minlen=0.1)
    lens = CH_PRI_LITE if lite else CH_PRI
    for i, (u, v, L, W) in enumerate(pri):
        w = 0.05 + 0.03 * (len(pri) - 1 - i)
        if mid:
            f = P("Outer", u, v, fang(lay, u), L * 0.9, 0.62 * wl, 0.28, w, "point", "glass", ch=0.05, role="flight",
                  uu=u)
            out.append(f)
            overlay(out, f, along(f, 0.45), along(f, 0.93), 0.6 * f["W"], 0.05, "x", "point", glow=True, minlen=0.1)
        else:
            clock_hand(out, "Outer", u, v, fang(lay, u), lens[i], (0.62 if i % 2 == 0 else 0.74) * wl, w, "steel")
    sock = stud(out, a[2], 0.5, 0.0, 0.44, 0.04, "brass_hi", shape="oct")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.26, 0.08, "x", shape="hex", glow=True)
    return out


def build_chrono_gears(cfg, rmps, geos):
    """T13: a brass gear behind each shoulder facing the back camera (hub, raised boss, ten teeth) with a turquoise Neon
    jewel; spin_axis_torso makes the game turn them about the back axis, the axis the wings beat round"""
    p = shoulder_pivot(cfg)
    face = Matrix.Rotation(-math.pi / 2, 4, "X")              # thickness -> +Y (toward the back camera)
    dirs = {}
    for name, sx in (("GearL", 1), ("GearR", -1)):
        c = Vector((sx * CH_GEAR["x"], CH_GEAR["y"], p.z))
        g, gg = Geo(), Geo()
        box_piece(g, c, (1.0, 1.0, 0.2), rmps["brass"], cfg["tint"], face, ch=0.05, shape="oct")
        box_piece(g, c + Vector((0, 0.1, 0)), (0.56, 0.56, 0.14), rmps["brass_hi"], cfg["tint"], face, ch=0.03,
                  shape="oct")
        for i in range(10):                    # evenly round, so the part's box centre is the hub (the spin centre)
            ang = 2 * math.pi * (i + 0.5) / 10
            box_piece(g, c + Vector((math.cos(ang), 0.0, math.sin(ang))) * 0.53, (0.24, 0.2, 0.16), rmps["brass"],
                      cfg["tint"], Matrix.Rotation(-ang, 4, "Y") @ face, ch=0.0)
        box_piece(gg, c + Vector((0, 0.2, 0)), (0.32, 0.32, 0.1), None, None, face, ch=0.0, white=True, shape="hex")
        geos[name] = (g, c, None, "extra")
        geos[name + "Glow"] = (gg, c, name, "glow")
        dirs[name] = [0.0, 0.0, 1.0]
    return dirs


def leaf(out, seg, u, v, ang, L, W, w, pal, tip=0.7, T=0.28, role="flight"):
    """T14: a leaf feather: a body flaring from a narrow stalk to its widest at `tip` of its length (darker at the stalk),
    a pointed lime-gold Neon tip sleeving the body's end (0.04 wider and thicker) and a pale midrib"""
    h, Lb = W / 2, tip * L
    b = P(seg, u, v, ang, Lb, W, T, w, "block", pal, pts=[(0, -0.3 * h), (Lb, -h), (Lb, h), (0, 0.3 * h)], ch=0.05,
          grad=0.55, role=role, uu=u)
    out.append(b)
    tu, tv = along(b, (Lb - 0.1) / Lb)
    Lt, hc = L - Lb + 0.1, h + 0.02
    out.append(P(seg, tu, tv, ang, Lt, W + 0.04, T + 0.04, w, "block", "x", glow=True, ch=0.0, role="tip", uu=u,
                 pts=[(0, -hc), (0.25 * Lt, -hc), (Lt, 0), (0.25 * Lt, hc), (0, hc)]))
    ridge(out, b, 0.06, 0.99, 0.0, 0.07, 0.04, "vein", minlen=0.1)
    return b


def lantern(out, seg, p0, w, dr, S=0.3, string=0.4):
    """T14: a gold Neon lantern bead hanging on a dark string from canonical point p0 along dr (straight down at rest)"""
    p1 = (p0[0] + dr[0] * string, p0[1] + dr[1] * string)
    out.append(bar(seg, p0, p1, 0.06, 0.06, w, "string", ch=0.0))
    q0 = (p1[0] - dr[0] * 0.04, p1[1] - dr[1] * 0.04)
    out.append(bar(seg, q0, (q0[0] + dr[0] * S, q0[1] + dr[1] * S), S, S, w, "x", "oct", glow="Lamp", ch=0.0))


def plan_canopy(lay):
    """T14: a bark branch for the arm (furrows, a knot, a leafy sprig on the top pair's leading edge), small moss leaves
    for coverts, leaf feathers from a deep-green stalk to a glowing lime-gold tip, gold Neon lanterns hanging on strings
    under the top pair's trailing edge; the Mid pair pale-gold maple-seed blades (a seed knob at the root, veins)"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    wl = 1.15 if lite else 1.0
    out = arm(pal="bark", knuckle="bark2", end="round3")
    a = out[:6]
    for p in (a[1], a[3]):                     # bark furrows
        ridge(out, p, 0.06, 0.94, 0.16 * p["W"], 0.06, 0.04, "knot")
    stud(out, a[1], 0.62, -0.12 * a[1]["W"], 0.2, 0.05, "knot", shape="oct")
    if not lite:                               # a sprig off the leading edge: a twig and one leaf
        tw = P("Inner", 1.25, -0.12, 48, 0.75, 0.16, 0.22, 0.97, "block", "bark2", ch=0.03)
        out.append(tw)
        leaf(out, "Inner", *along(tw, 0.85), 66, 0.75, 0.42, 0.97, "leaf", role="sprig")
    covs = rows_of("cov1", COV1, lay)
    cnt = {"Inner": sum(r[0] < J for r in covs), "Outer": sum(r[0] >= J for r in covs)}
    n = {"Inner": 0, "Outer": 0}
    for u, v, L, W in covs:
        seg = "Inner" if u < J else "Outer"
        L, W = L * 1.4, W * 1.05 * wl
        c = P(seg, u, v, fang(lay, u), L, W, 0.3, (0.64 if seg == "Inner" else 0.56) + 0.025 * (cnt[seg] - 1 - n[seg]),
              "block", "leaf2", pts=[(0, -0.2 * W), (0.5 * L, -0.5 * W), (L, 0), (0.5 * L, 0.5 * W), (0, 0.2 * W)],
              ch=0.05, grad=0.35, uu=u)
        n[seg] += 1
        out.append(c)
        ridge(out, c, 0.1, 0.85, 0.0, 0.06, 0.04, "vein", minlen=0.1)
    sec, pri = rows_of("sec", SEC, lay), rows_of("pri", PRI, lay)
    fl = [("Inner", r, 0.24 + 0.04 * (len(sec) - 1 - i)) for i, r in enumerate(sec)] + \
         [("Outer", r, 0.05 + 0.04 * (len(pri) - 1 - i)) for i, r in enumerate(pri)]
    leaves = []
    for seg, (u, v, L, W), w in fl:
        ang = fang(lay, u)
        if mid:                                # maple seed: a pale-gold blade flaring to a round end, the seed on top
            f = P(seg, u, v, ang, L * 0.85, 0.95 * wl, 0.26, w, "round", "seedwing", rw=0.42, rr=0.7, ch=0.05,
                  grad=0.3, role="flight", uu=u)
            out.append(f)
            out.append(P(seg, u - 0.08 * math.cos(math.radians(ang)), v - 0.08 * math.sin(math.radians(ang)), ang,
                         0.6, 0.46, 0.34, w + 0.05, "round3", "seed", rr=0.8, ch=0.05))
            for s in (0.16, -0.16):
                ridge(out, f, 0.3, 0.86, s * f["W"], 0.06, 0.04, "seedvein", minlen=0.1)
        else:
            leaves.append((seg, leaf(out, seg, u, v, ang, L * (0.92 if seg == "Outer" else 1.0), (1.0 if seg == "Outer"
                                                                                                   else 0.92) * wl, w,
                                     "leaf"), L * (0.92 if seg == "Outer" else 1.0), w))
    if lay["layer"] == "Top":                  # lanterns under the trailing edge: from secondaries 1, 3, primaries 1, 3
        dr = plumb(lay)
        for k in (1, 3, 5, 7):
            seg, b, L, w = leaves[k]
            a0 = math.radians(b["ang"])
            lantern(out, seg, (b["u"] + (L - 0.12) * math.cos(a0), b["v"] + (L - 0.12) * math.sin(a0)), w, dr)
    return out


def water(seed):
    """T15 membrane pixels: deep aqua under the arm to pale aqua at the edge, a net of caustic light, a few sparkles"""
    def fn(u, v):
        c = mixc((40, 168, 186), (150, 238, 230), smooth(0.4, 3.6, -v))
        if abs(vnoise(u * 1.4 + seed, v * 1.4, 5) - 0.5) < 0.06:
            c = mixc(c, (222, 255, 250), 0.6)
        if hsh(round(u * 3.1), round(v * 3.3), seed) > 0.95:
            return (246, 255, 252)
        return c
    return fn


# T15 ray fin: (segment, rib root, rib end) in canonical studs on the top wing; the ends draw a delta with a long tip
TIDE = [("Inner", (0.15, -0.5), (-0.05, -3.6)), ("Inner", (1.1, -0.5), (1.15, -3.95)),
        ("Inner", (2.0, -0.5), (2.45, -4.05)), ("Outer", (2.45, -0.45), (3.8, -3.85)),
        ("Outer", (3.1, -0.4), (5.0, -3.3)), ("Outer", (3.8, -0.4), (6.05, -2.45)),
        ("Outer", (4.5, -0.45), (7.05, -1.55)), ("Outer", (5.1, -0.55), (8.1, -0.75))]
TIDE_LITE = (0, 2, 3, 5, 7)


def plan_tide(lay):
    """T15: a ray's fin: a pearl leading edge, pearl ribs fanning to a delta outline with a long pointed tip, translucent
    aqua water membranes between them (pixel panels with a caustic net), a scalloped coral frill along the trailing edge
    and a glowing pearl on every rib end; the Mid pair ribbons of aqua glass water (four pieces each, long enough to
    stream out below the top fins), each with a Neon foam line"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    out = arm(pal="pearl", knuckle="pearl2", end="round3")
    if mid:                                    # ribbons: three glass pieces each, zig-zagging, each on the one before
        for j, u in enumerate((0.3, 1.3, 2.5, 3.4, 4.3)):
            seg = "Inner" if u < J else "Outer"
            p, ang = (u, -0.5), fang(lay, u)
            for k, (L, W, d) in enumerate(((1.2, 0.5, 12), (1.1, 0.42, -12), (1.0, 0.34, 10), (0.9, 0.26, -8))):
                r = P(seg, p[0], p[1], ang + d, L, W, 0.26, 0.26 + 0.03 * k - 0.01 * j, "round3", "water", ch=0.05,
                      rr=0.7, role="flight", uu=u)
                out.append(r)
                ridge(out, r, 0.12, 0.82, 0.0, 0.07, 0.04, "x", glow=True, minlen=0.1)
                p = along(r, (L - 0.14) / L)
        return out
    ribs = [r for i, r in enumerate(TIDE) if not lite or i in TIDE_LITE]
    pcs = []
    for i, (seg, r0, r1) in enumerate(ribs):
        last = i == len(ribs) - 1
        rb = bar(seg, r0, r1, 0.3 if last else 0.24, 0.34, 0.72, "pearl", "point" if last else "round3", ch=0.06,
                 rr=0.8, role="rib")
        out.append(rb)
        pcs.append(rb)
    for i in range(len(ribs) - 1):
        seg = ribs[i][0]
        q = [ribs[i][1], ribs[i][2], ribs[i + 1][2], ribs[i + 1][1]]
        out.append(quad_panel(seg, q, 0.24, 0.5, water(i * 2.3), 3, 5))
        e0, e1 = ribs[i][2], ribs[i + 1][2]
        ex, ey = e1[0] - e0[0], e1[1] - e0[1]
        el = math.hypot(ex, ey)
        nx, ny = ey / el, -ex / el
        mx, my = (e0[0] + e1[0]) / 2 - (ribs[i][1][0] + ribs[i + 1][1][0]) / 2, (e0[1] + e1[1]) / 2 - (
            ribs[i][1][1] + ribs[i + 1][1][1]) / 2
        if nx * mx + ny * my < 0:              # the normal that points away from the arm
            nx, ny = -nx, -ny
        for t in (0.27, 0.73):                 # coral scallops standing out of the edge
            cx, cy = e0[0] + ex * t - nx * 0.18, e0[1] + ey * t - ny * 0.18
            out.append(P(seg, cx, cy, math.degrees(math.atan2(ny, nx)), 0.44, 0.52, 0.22, 0.58, "round3", "coral",
                         ch=0.0, rr=0.7))
    for (seg, r0, r1), rb in zip(ribs, pcs):   # a glowing pearl on every rib end
        S = 0.4 if seg == "Inner" else 0.36
        a0 = math.radians(rb["ang"])
        out.append(P(seg, r1[0] - S / 2 * math.cos(a0), r1[1] - S / 2 * math.sin(a0), rb["ang"], S, S, 0.34, 0.76, "oct",
                     "x", glow=True, ch=0.0))
    return out


# T16: the primaries' spectrum tips, wrist to wingtip (each its own Neon part: TIERS glow[<name>])
SPECTRUM = ("Violet", "Blue", "Green", "Yellow", "Orange", "Red")
FL_HALO = dict(c=(0.0, 2.75, 0.15), R=0.92)    # T16 halo: centre (Blender) and radius


def plan_firstlight(lay):
    """T16: pearl crystal feathers (cut-corner coverts in two rows, prism flights with a gold quill and a white facet line,
    every bevel gold) on a gold arm; the top pair's primaries fan wide and upswept (TIERS layers: past the leading edge,
    rays of a rising sun, so its outline is not the T10-T12 bird fan); every primary's tip a Neon prism in one spectrum
    colour, violet at the wrist to red at the wingtip, so the span shows the whole spectrum in order; a white-gold Neon star in the wrist; the Mid pair solid
    white-gold Neon light blades. The halo behind the shoulders is the extra (build_halo)"""
    mid, lite = lay["layer"] == "Mid", lay["lite"]
    o = dict(cov1="blunt", cov2="blunt", p1="pearl2", p2="pearl2", pf="pearl", flight="gem", sec="gem", lp=1.12)
    if lite:
        o.update(rows=("cov1",), l1=1.4, w1=1.05)
    out = arm(pal="gold", knuckle="pearl", end="round3") + feather_rows(o, lay)
    a = out[:6]
    if mid:                                    # light blades: every flight feather (filler too) solid Neon
        for f in [p for p in out if p.get("role") == "flight"]:
            f.update(glow=True, ch=0.0)
    else:
        for f in flights_of(out):
            if f["seg"] == "Outer":
                out.append(cap_of(f, "x", 0.3, SPECTRUM[pri_index(f)], "gem", grow=0.1, rr=0.9))
            t1 = 0.99 if f["seg"] == "Outer" else 1 - 0.75 * f["W"] / f["L"]      # an uncapped gem tapers at its end
            ridge(out, f, 0.03, t1, 0.14 * f["W"], 0.1, 0.05, "gold_hi", minlen=0.15)
            ridge(out, f, 0.1, t1 - 0.04, -0.2 * f["W"], 0.07, 0.04, "facet", minlen=0.15)
    sock = stud(out, a[2], 0.5, 0.0, 0.46, 0.04, "gold", shape="oct")
    if sock:
        stud(out, sock, 0.5, 0.0, 0.28, 0.08, "x", shape="hex", glow=True)
    return out


def build_halo(cfg, rmps, geos):
    """T16: a small halo behind the shoulders facing the back camera: a gold ring (16 blocks, thickness alternating so no
    two share a face plane) with four gold sparks on it, round a white-gold Neon ring; spin_axis_torso makes the game
    turn it about the back axis (the sparks show the turn)"""
    c, R = Vector(FL_HALO["c"]), FL_HALO["R"]
    face = Matrix.Rotation(-math.pi / 2, 4, "X")
    g, gg = Geo(), Geo()
    n = 16
    for i in range(n):
        ang = 2 * math.pi * i / n
        rot = Matrix.Rotation(-ang - math.pi / 2, 4, "Y") @ face     # length along the tangent
        d = Vector((math.cos(ang), 0.0, math.sin(ang)))
        box_piece(g, c + d * R, (2 * math.pi * R / n * 1.04, 0.17, 0.12 + 0.04 * (i % 2)), rmps["gold"], cfg["tint"],
                  rot, ch=0.03)
        box_piece(gg, c + d * (R - 0.12), (2 * math.pi * (R - 0.12) / n * 1.04, 0.1, 0.08 + 0.02 * (i % 2)), None,
                  None, rot, ch=0.0, white=True)
    for i in range(4):
        ang = 2 * math.pi * (i + 0.5) / 4
        d = Vector((math.cos(ang), 0.0, math.sin(ang)))
        box_piece(g, c + d * (R + 0.06), (0.5, 0.26, 0.2), rmps["gold_hi"], cfg["tint"],
                  Matrix.Rotation(-ang, 4, "Y") @ face, ch=0.0, shape="point2")
    geos["LightHalo"] = (g, c, None, "extra")
    geos["LightHaloGlow"] = (gg, c, "LightHalo", "glow")
    return {"LightHalo": [0.0, 0.0, 1.0]}


# ------------------------------------------------------------------------------------------------ tier table
# span = top pair tip to tip (studs); pal = base sRGB per palette key; glow = colour per (layer, segment); tint = shadows

TIERS = {
    "FeatherStarter": dict(
        tier=1, span=11.6, plan=plan_starter, tint=(122, 112, 196),
        pal=dict(arm=(255, 247, 230), knuckle=(255, 196, 62), cov1=(255, 251, 241), cov2=(250, 245, 232),
                 flight=(255, 252, 245), tip=(255, 186, 46), quill=(255, 200, 80), pearl=(255, 250, 242),
                 trim=(255, 222, 150), tiprim=(255, 236, 150), cream=(255, 236, 196)),
        hi=dict(tip=(255, 232, 120), knuckle=(255, 236, 140), quill=(255, 226, 128)),
        rims=dict(cov1="trim", cov2="cream", flight="cream", tip="tiprim"), flat=("flight", "tip")),
    "PrismFeathers": dict(
        tier=2, span=12.2, plan=plan_prism, tint=(160, 120, 220),
        pal=dict(arm=(255, 236, 248), knuckle=(214, 190, 255), c1=(255, 196, 228), c2=(218, 196, 255),
                 cf=(176, 220, 255), facet=(255, 250, 255), socket=(176, 140, 236), sheen=(255, 244, 252)),
        hi=dict(facet=(255, 255, 255)),
        rims=dict(c1="sheen", c2="sheen", cf="sheen", arm="sheen"), flat=("cf",),
        span_pal=dict(c1=((255, 190, 226), (222, 196, 255), (186, 222, 255)),
                      c2=((248, 178, 222), (206, 184, 255), (168, 214, 255)),
                      cf=((255, 205, 234), (214, 198, 255), (160, 216, 255))),
        glow={("Top", "Inner"): (255, 140, 214), ("Top", "Outer"): (120, 214, 255),
              ("Bottom", "Inner"): (190, 150, 255), ("Bottom", "Outer"): (140, 255, 226)}),
    "ThunderWings": dict(
        tier=3, span=12.8, plan=plan_thunder, tint=(18, 22, 96),
        pal=dict(arm=(34, 58, 150), knuckle=(80, 170, 255), cov1=(70, 132, 240), cov2=(52, 108, 226),
                 blade=(60, 128, 246), barb=(86, 158, 255), edge=(150, 232, 255)),
        hi=dict(blade=(150, 210, 255), barb=(170, 222, 255), cov1=(150, 205, 255), edge=(214, 250, 255)),
        rims=dict(blade="edge", barb="edge", cov1="edge"), flat=("blade", "barb"),
        glow={k: (70, 238, 255) for k in (("Top", "Inner"), ("Top", "Outer"), ("Bottom", "Inner"), ("Bottom", "Outer"))}),
    "AeroJets": dict(
        tier=4, span=13.4, plan=plan_aero, tint=(46, 66, 120),
        pal=dict(white=(238, 243, 250), slate=(84, 98, 124), slate2=(108, 122, 148), thr=(92, 104, 128),
                 thr2=(232, 238, 248), seamd=(62, 74, 98), rivet=(160, 172, 194), vent=(40, 48, 66),
                 white2=(194, 206, 224), slate_hi=(150, 166, 194)),
        rims=dict(white="white2", slate="slate_hi", slate2="slate_hi"),
        glow={k: (56, 226, 255) for k in (("Top", "Inner"), ("Top", "Outer"), ("Bottom", "Inner"), ("Bottom", "Outer"),
                                          ("Thruster", None))}),
    "LunarShards": dict(
        tier=5, span=14.0, plan=plan_lunar, tint=(64, 84, 182),
        pal=dict(silver=(208, 218, 236), shard=(176, 206, 255), shard_tip=(132, 168, 252), shard_hi=(206, 228, 255),
                 ring=(214, 224, 242), facet=(232, 244, 255), ice=(238, 248, 255)),
        hi=dict(facet=(250, 254, 255)),
        rims=dict(shard="ice", shard_tip="ice", shard_hi="ice", silver="ice"), flat=("shard", "shard_tip", "shard_hi"),
        glow={k: (110, 236, 255) for k in (("Top", "Inner"), ("Top", "Outer"), ("Bottom", "Inner"), ("Bottom", "Outer"))}
        | {("MoonRing", None): (196, 238, 255)}),
    "GalaxyWings": dict(
        tier=6, span=14.6, plan=plan_galaxy, tint=(64, 22, 112),
        # three pairs in separate sectors (back view): top ribs -8..+46 deg, middle -26..+8, bottom -26..-52
        layers=dict(Top=dict(fan=(-60, -6)), Mid=dict(theta=14, fan=(-40, -6), root=(0.45, 0.55, -0.2)),
                    Bottom=dict(theta=-60, fan=(-34, -8))),
        pal=dict(gold=(255, 196, 64), gold_hi=(255, 214, 96), panel=(110, 44, 190), inlay=(132, 54, 214),
                 gold_rim=(255, 232, 150)),
        hi=dict(gold=(255, 240, 160), gold_hi=(255, 246, 186)), rims=dict(gold="gold_rim", gold_hi="gold_rim"),
        glow={("Top", "Inner"): (178, 96, 255), ("Top", "Outer"): (255, 92, 226), ("Bottom", "Inner"): (178, 96, 255),
              ("Bottom", "Outer"): (255, 92, 226), ("Mid", "Inner"): (178, 96, 255), ("Mid", "Outer"): (255, 92, 226)}),
    # Day 16: three pairs like T6 (Mid between Top and Bottom in its own sector), span +0.4 a tier past T6's 15.3
    "MagmaWings": dict(
        tier=7, span=15.6, plan=plan_magma, tint=(120, 28, 16),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(rock=(55, 35, 40), rock2=(70, 44, 48), rock_hi=(96, 58, 54), plate=(55, 35, 40), rock_rim=(170, 74, 44)),
        hi=dict(rock=(92, 74, 90), rock2=(104, 84, 98), rock_hi=(150, 104, 92), plate=(92, 74, 90),
                rock_rim=(255, 136, 64)),
        rims=dict(rock="rock_rim", rock2="rock_rim", rock_hi="rock_rim", plate="rock_rim"), flat=("plate",),
        glow={(ly, sg): (255, 110, 30) if sg == "Inner" else (255, 150, 50)
              for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}),
    "SaturnWings": dict(
        tier=8, span=16.0, plan=plan_saturn, extra=build_saturn, tint=(30, 80, 176),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(ice=(150, 225, 255), ice_arm=(178, 232, 255), frost=(206, 242, 255), frost2=(186, 234, 255),
                 gold=(255, 210, 90), gold_hi=(255, 224, 128), orb=(104, 184, 240), frost_rim=(240, 252, 255),
                 gold_rim=(255, 238, 166)),
        hi=dict(ice=(194, 240, 255), frost=(246, 253, 255), gold=(255, 240, 170), gold_hi=(255, 246, 190)),
        rims=dict(ice="frost_rim", ice_arm="frost_rim", frost="frost_rim", frost2="frost_rim", orb="frost_rim",
                  gold="gold_rim", gold_hi="gold_rim"), flat=("ice", "frost", "frost2", "orb"),
        glow={(ly, sg): (120, 228, 255) for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}
        | {("SaturnRing", None): (170, 240, 255)}),
    "CyberWings": dict(
        tier=9, span=16.4, plan=plan_cyber, extra=build_cyber_thruster, tint=(34, 20, 84),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(hull=(40, 40, 60), hull2=(58, 56, 86), trim=(160, 90, 255)),
        hi=dict(hull=(96, 98, 132), hull2=(116, 114, 156), trim=(206, 160, 255)),
        rims=dict(hull="trim", hull2="trim"), flat=("hull", "hull2"),
        glow={(ly, sg): (160, 90, 255) if ly == "Mid" else (90, 255, 150)
              for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")} | {("Thruster", None): (90, 255, 150)}),
    # Day 17: tiers 10-12, three pairs as T7-T9, span +0.4 a tier (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.3-1.5, 1.10)
    "HorizonWings": dict(
        tier=10, span=16.8, plan=plan_horizon, extra=build_horizon, tint=(70, 30, 110),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(glass=(16, 12, 28), glass2=(28, 22, 46), uv=(46, 24, 96), uv2=(58, 34, 116), gold=(255, 184, 64),
                 orb=(12, 9, 20), gold_rim=(255, 186, 72), uv_rim=(160, 104, 255), sheen=(96, 84, 146)),
        hi=dict(glass=(78, 66, 120), glass2=(92, 80, 136), uv=(120, 86, 210), uv2=(136, 104, 226), gold=(255, 226, 140),
                orb=(64, 52, 100), gold_rim=(255, 230, 150), uv_rim=(206, 170, 255)),
        rims=dict(glass="gold_rim", glass2="gold_rim", uv="uv_rim", uv2="uv_rim"), flat=("glass", "glass2", "uv", "uv2"),
        glow={(ly, sg): (150, 90, 255) if ly == "Mid" else (255, 184, 64)
              for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")} | {("HorizonOrb", None): (255, 184, 64)}),
    "OlympianWings": dict(
        tier=11, span=17.2, plan=plan_olympian, tint=(160, 128, 80),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(marble=(250, 246, 238), marble2=(240, 234, 222), marble_arm=(246, 242, 232), plume=(252, 250, 244),
                 gold=(255, 206, 70), gold2=(240, 184, 58), gold_hi=(255, 228, 120), leaf=(255, 204, 72),
                 marble_rim=(255, 232, 180), gold_rim=(255, 236, 150)),
        hi=dict(gold=(255, 240, 160), gold2=(255, 226, 130), gold_hi=(255, 246, 190), leaf=(255, 238, 150)),
        rims=dict(marble="marble_rim", marble2="marble_rim", marble_arm="marble_rim", plume="marble_rim",
                  gold="gold_rim", gold2="gold_rim", gold_hi="gold_rim"), flat=("plume", "gold", "gold_hi"),
        glow={(ly, sg): (255, 250, 222) for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}),
    "AstralWings": dict(
        tier=12, span=17.6, plan=plan_astral, tint=(24, 120, 130),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(teal=(190, 236, 236), teal2=(88, 178, 186), clear=(228, 246, 248), clear2=(214, 240, 244),
                 rose=(236, 156, 128), rose_hi=(255, 190, 160), frost=(240, 254, 252), rose_rim=(255, 214, 194),
                 rb0=(255, 96, 112), rb1=(255, 160, 70), rb2=(255, 226, 80), rb3=(96, 224, 130), rb4=(80, 170, 255),
                 rb5=(168, 110, 255)),
        hi=dict(teal=(228, 252, 250), teal2=(150, 224, 228), clear=(250, 255, 255), clear2=(240, 252, 254),
                rose=(255, 212, 190), rose_hi=(255, 226, 206)),
        rims=dict(teal="frost", teal2="frost", clear="frost", clear2="frost", rose="rose_rim", rose_hi="rose_rim"),
        flat=("teal", "teal2", "clear", "clear2"),
        glow={(ly, sg): (240, 250, 255) for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}),
    # Day 18: tiers 13-16, three pairs as T7-T12, span +0.4 a tier (docs/DAY17_SECTIONS_PETS_DESIGN.md 1.6-1.10)
    "ChronoWings": dict(
        tier=13, span=18.0, plan=plan_chrono, extra=build_chrono_gears, tint=(72, 40, 84),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(brass=(196, 140, 70), brass_hi=(226, 176, 92), bronze=(150, 100, 52), steel=(38, 62, 138),
                 spine=(236, 188, 98), glass=(206, 234, 238), brass_rim=(246, 204, 120), glass_rim=(244, 252, 255)),
        hi=dict(steel=(92, 132, 214), brass=(255, 214, 140), brass_hi=(255, 226, 150), bronze=(204, 150, 84),
                glass=(240, 252, 255), spine=(255, 226, 150)),
        rims=dict(steel="brass_rim", brass="brass_rim", brass_hi="brass_rim", bronze="brass_rim", glass="glass_rim"),
        flat=("steel", "glass"),
        glow={(ly, sg): (255, 206, 120) if ly == "Mid" else (64, 224, 200)
              for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}
        | {("GearL", None): (64, 224, 200), ("GearR", None): (64, 224, 200)}),
    "CanopyWings": dict(
        tier=14, span=18.4, plan=plan_canopy, tint=(10, 56, 40),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(bark=(120, 80, 50), bark2=(96, 62, 40), knot=(64, 40, 26), leaf=(40, 150, 90), leaf2=(34, 112, 64),
                 vein=(150, 222, 120), string=(80, 56, 36), seedwing=(255, 220, 130), seed=(170, 116, 56),
                 seedvein=(226, 164, 70), leaf_rim=(120, 204, 110), bark_rim=(164, 118, 78), seed_rim=(255, 244, 206)),
        hi=dict(leaf=(110, 200, 120), leaf2=(84, 160, 96), bark=(168, 122, 82), bark2=(140, 98, 64),
                seedwing=(255, 240, 190), seed=(214, 160, 90)),
        rims=dict(leaf="leaf_rim", leaf2="leaf_rim", bark="bark_rim", bark2="bark_rim", seedwing="seed_rim",
                  seed="seed_rim"),
        flat=("leaf", "seedwing"),
        glow={(ly, sg): (205, 240, 100) for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}
        | {"Lamp": (255, 214, 110)}),
    "TideWings": dict(
        tier=15, span=18.8, plan=plan_tide, tint=(20, 100, 130),
        layers=dict(Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(pearl=(250, 244, 236), pearl2=(236, 226, 232), coral=(255, 128, 140), panel=(96, 206, 212),
                 water=(96, 214, 226), pearl_rim=(255, 252, 246), coral_rim=(255, 196, 200), water_rim=(220, 255, 250)),
        hi=dict(pearl=(255, 255, 252), pearl2=(255, 246, 250), coral=(255, 178, 186), water=(170, 246, 246)),
        rims=dict(pearl="pearl_rim", pearl2="pearl_rim", coral="coral_rim", water="water_rim"),
        flat=("water", "coral"),
        glow={(ly, sg): (190, 255, 245) if ly == "Mid" else (255, 240, 206)
              for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}),
    "FirstLightWings": dict(
        tier=16, span=19.2, plan=plan_firstlight, extra=build_halo, tint=(112, 92, 176),
        layers=dict(Top=dict(fan=(-62, 16)), Mid=dict(theta=14, fan=(-48, -14), root=(0.45, 0.55, -0.2))),
        pal=dict(pearl=(252, 248, 238), pearl2=(236, 230, 250), gold=(222, 160, 52), gold_hi=(255, 210, 100),
                 facet=(255, 255, 255), pearl_rim=(255, 226, 140), gold_rim=(255, 226, 140)),
        hi=dict(pearl=(255, 255, 252), pearl2=(250, 248, 255), gold=(255, 220, 130), gold_hi=(255, 236, 170)),
        rims=dict(pearl="pearl_rim", pearl2="pearl_rim", gold="gold_rim", gold_hi="gold_rim"),
        flat=("pearl", "pearl2"),
        glow={(ly, sg): (255, 236, 170) for ly in ("Top", "Mid", "Bottom") for sg in ("Inner", "Outer")}
        | {"Violet": (140, 60, 255), "Blue": (40, 110, 255), "Green": (40, 220, 90), "Yellow": (255, 220, 40),
           "Orange": (255, 120, 20), "Red": (255, 40, 50), ("LightHalo", None): (255, 236, 170)}),
}


# ------------------------------------------------------------------------------------------------ build

def ramps_for(cfg):
    his = cfg.get("hi", {})
    return {k: ramp(v, cfg["tint"], his.get(k)) for k, v in cfg["pal"].items()}


def piece_ramp(cfg, rmps, pc, span_u):
    sp = cfg.get("span_pal", {}).get(pc["pal"])
    if sp and "uu" in pc:
        t = max(0.0, min(1.0, pc["uu"] / span_u))
        base = mixc(sp[0], sp[1], t * 2) if t < 0.5 else mixc(sp[1], sp[2], t * 2 - 1)
        return ramp(base, cfg["tint"])
    return rmps.get(pc["pal"], rmps.get("arm") or next(iter(rmps.values())))


def front(plan):
    """the chest side (2026-12-22: the films look at the player from the front, where every wing was one plain sheet):
    each feather gets a bevelled rim, a row of lining scales runs under the arm as on a real wing, and every detail of
    the back is laid here as well. Worked out on a copy turned back to front (w -> -w), where the front is a back and
    the helpers above do the trimming; returns the new pieces"""
    mir, twin = [], {}
    for pc in plan:
        if pc.get("role") == "ov":
            continue
        if pc.get("role") in ("flight", "plate", "rib", "tip") and not pc.get("glow"):
            pc["cb"] = 0.05
        m = twin[id(pc)] = dict(pc, w=-pc["w"])
        mir.append(m)
    n = len(mir)
    low = max((m["w"] + m["T"] / 2 for m in mir if m.get("role") in ("flight", "plate", "tip") or "quad" in m), default=0.1)
    for i, c in enumerate(sorted((p for p in plan if p.get("lining")), key=lambda p: p["u"])):
        mir.append(dict(c, L=c["L"] * (1.5 if c["L"] < 1 else 0.9), T=0.2, w=low - 0.05 + 0.02 * i, ch=0.06, grad=0.2))
    for pc in plan:                             # a slim arm along the leading edge (no shoulder block: it would stand
        # in the player's back; not as deep as the wing: seen from above that made the edge a slab)
        if pc.get("role") in (None, "facet") and pc["T"] >= 0.38 and "quad" not in pc and pc["u"] > 0.3 \
                and not pc.get("glow") and not pc.get("lining"):
            top = low + 0.12 + 0.4 * (pc["T"] - 0.4)
            m = dict(pc, T=0.36, w=top - 0.18, W=0.84 * pc["W"])
        elif pc.get("role") == "rib":           # T6: the gold ribs show through the nebula
            m = dict(pc, T=0.16, w=low + 0.02, W=0.55 * pc["W"], ch=0.0)
        else:
            continue
        twin[id(pc)] = m
        mir.append(m)
    REC[0] = False
    for fn, a, kw, r in ASKS:
        kw = {k: v for k, v in kw.items() if k != "hosts"}
        if fn.__name__ in ("overlay", "ridge_best"):
            h = twin.get(id(a[0]))
            if h is None or "quad" in h:
                continue
            s, c = math.sin(math.radians(h["ang"])), math.cos(math.radians(h["ang"]))
            du, dv = (a[2][0] - a[1][0], a[2][1] - a[1][1]) if fn.__name__ == "overlay" else (0, 0)
            if abs(du * c + dv * s) > abs(dv * c - du * s):     # a strip along the feather: the open vane is the other
                # one here, so mirrored about its middle (one that crosses it is part of a band over all feathers)

                def over(p):
                    d = (p[1] - h["v"]) * c - (p[0] - h["u"]) * s
                    return (p[0] + 2 * d * s, p[1] - 2 * d * c)
                a = (h, over(a[1]), over(a[2])) + a[3:]
            else:
                a = (h,) + a[1:]
        q = fn(mir, *a, **kw)
        if r is not None and q is not None:
            twin[id(r)] = q
    REC[0] = True
    return [dict(m, w=-m["w"], cb=m.get("ch", 0.08), ch=0.0, nof=True, nob=False) for m in mir[n:]]


def build_wing(cfg, rmps, layer, side, k, geos, pivots):
    """one wing (layer, side) into geos[(layer, seg, side, glow)]; records the Inner / Outer pivots"""
    lp = dict(LAYERS[layer], **cfg.get("layers", {}).get(layer, {}))
    ks = k * lp["size"]
    ASKS.clear()
    plan = cfg["plan"](dict(lp, lite=layer != "Top", layer=layer, ks=ks))
    plan = scale_plan(plan + front(plan), ks, lp["tk"])
    M = wing_matrix(side, lp["theta"], lp["phi"], lp["tilt"], lp["root"], lp["vflip"])
    flip = M.to_3x3().determinant() < 0
    for pc in plan:
        if not pc.get("glow"):
            if pc["pal"] in cfg.get("rims", {}):
                pc["_rimr"] = rmps[cfg["rims"][pc["pal"]]]
            if pc["pal"] in cfg.get("flat", ()):
                pc["flat"] = True
        key = (layer, pc["seg"], side, pc.get("glow") or False)      # Day 18: a named glow class gets its own part
        g = geos.setdefault(key, Geo())
        if "quad" in pc:
            quad_slab(g, pc, M, flip, rmps["panel"], cfg["tint"])
        else:
            slab(g, pc, M, flip, piece_ramp(cfg, rmps, pc, 5.0 * ks), cfg["tint"], white=bool(pc.get("glow")))
    wm = 0.6 * lp["tk"]
    pivots[(layer, "Inner", side)] = M @ Vector((0.0, -0.36 * ks, wm))
    pivots[(layer, "Outer", side)] = M @ Vector((J * ks, -0.32 * ks, wm))


def half_span(cfg, k):
    geos, piv = {}, {}
    build_wing(cfg, ramps_for(cfg), "Top", "L", k, geos, piv)
    return max(p.x for key, g in geos.items() for p in g.v)


def fit_k(cfg):
    k = 1.0
    for _ in range(3):
        hs = half_span(cfg, k)
        r0 = LAYERS["Top"]["root"][0]
        k *= (cfg["span"] / 2 - r0) / max(hs - r0, 1e-3)
    return k


def mirror_geo(g):
    m = Geo()
    m.v = [Vector((-p.x, p.y, p.z)) for p in g.v]
    m.f = [list(reversed(f)) for f in g.f]
    m.c = [list(reversed(c)) for c in g.c]
    m.uv = [list(reversed(u)) for u in g.uv]
    return m


def box_piece(geo, center, size, rmp, tint, rot=Matrix.Identity(4), ch=0.06, white=False, shape="block"):
    """world-space bevelled block (extras): length along local X, width local Y, thickness local Z"""
    L, W, T = size
    M = Matrix.Translation(Vector(center)) @ rot @ Matrix.Translation(Vector((-L / 2, 0, 0)))
    pc = P("x", 0.0, 0.0, 0.0, L, W, T, 0.0, shape, "x", ch=ch, cb=ch)
    slab(geo, pc, M, M.to_3x3().determinant() < 0, rmp, tint, white=white)


def build_thrusters(cfg, rmps, geos):
    """T4: two boxy thrusters on the lower back, nozzles pointing down and a little back (exhaust along -Z, +Y)"""
    tilt = math.radians(28)
    rot = Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(math.radians(90), 4, "Y")   # local X -> down/back
    d = (rot @ Vector((1, 0, 0, 0))).to_3d().normalized()
    info = {}
    for i, sx in ((1, 1), (2, -1)):
        g, gg = Geo(), Geo()
        c = Vector((0.5 * sx, 0.95, -1.0))
        box_piece(g, c, (1.15, 0.72, 0.72), rmps["thr2"], cfg["tint"], rot, ch=0.1)                 # white housing
        box_piece(g, c - d * 0.2 + Vector((0, 0.3, 0.16)), (0.6, 0.5, 0.22), rmps["slate"], cfg["tint"], rot, ch=0.05)
        box_piece(g, c + d * 0.6, (0.32, 0.86, 0.86), rmps["slate"], cfg["tint"], rot, ch=0.08)         # nozzle collar
        box_piece(g, c + d * 0.84, (0.22, 0.68, 0.68), rmps["thr"], cfg["tint"], rot, ch=0.05)          # nozzle lip
        box_piece(gg, c + d * 0.93, (0.1, 0.52, 0.52), None, None, rot, ch=0.0, white=True)             # exhaust light
        r3 = rot.to_3x3()
        for zs in (0.39, -0.39):                                                                       # cooling fins
            box_piece(g, c + r3 @ Vector((-0.05, 0.0, zs)), (0.75, 0.44, 0.1), rmps["slate"], cfg["tint"], rot, ch=0.03)
        for xs in (-0.32, -0.12):                                                                      # intake slats
            box_piece(g, c + r3 @ Vector((xs, 0.38, -0.12)), (0.08, 0.1, 0.36), rmps["thr"], cfg["tint"], rot, ch=0.0)
        name = "Thruster%d" % i
        geos[name] = (g, c, None, "extra")
        geos[name + "Glow"] = (gg, c, name, "glow")
        info[name] = [round(v, 3) for v in to_torso(d)]
    return info


def build_ring(cfg, rmps, geos):
    """T5: a voxel moonstone ring on the back, in the XZ plane (faces the back camera), spun by the game about +Y"""
    c = Vector((0.0, 1.75, -0.72))
    g, gg = Geo(), Geo()
    n, R = 14, 1.22
    for i in range(n):
        a = 2 * math.pi * i / n
        rot = Matrix.Rotation(math.pi / 2 - a, 4, "Y") @ Matrix.Rotation(-math.pi / 2, 4, "X")   # thickness -> +Y
        p = c + Vector((R * math.cos(a), 0, R * math.sin(a)))
        box_piece(g, p, (2 * math.pi * R / n * 1.02, 0.3 + 0.08 * (i % 2), 0.22 + 0.08 * (i % 2)), rmps["ring"],
                  cfg["tint"], rot, ch=0.06)
        if i % 2:                                                  # rune notch glowing on every raised segment
            box_piece(gg, p + Vector((0.0, 0.17, 0.0)), (0.24, 0.12, 0.1), None, None, rot, ch=0.0, white=True)
    for i in range(4):
        a = 2 * math.pi * (i + 0.5) / 4
        rot = Matrix.Rotation(math.pi / 2 - a, 4, "Y") @ Matrix.Rotation(-math.pi / 2, 4, "X")
        p = c + Vector((R * math.cos(a), 0.0, R * math.sin(a)))
        box_piece(gg, p, (0.6, 0.56, 0.46), None, None, rot, ch=0.0, white=True, shape="point2")
    geos["MoonRing"] = (g, c, None, "extra")
    geos["MoonRingGlow"] = (gg, c, "MoonRing", "glow")
    return {"MoonRing": [0.0, 0.0, 1.0]}


def vc_material():
    m = bpy.data.materials.new("vc")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    return m


def make_obj(name, geo, pivot, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p - pivot) for p in geo.v], [], [tuple(f) for f in geo.f])
    me.update()
    assert len(me.polygons) == len(geo.f), name
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = ca
    arr = []
    for cols in geo.c:
        for c in cols:
            arr += [c[0] / 255.0, c[1] / 255.0, c[2] / 255.0, 1.0]   # sRGB value as stored (voxlib pre-encode)
    ca.data.foreach_set("color", arr)
    assert len(geo.uv) == len(geo.f), name
    uvl = me.uv_layers.new(name="UVMap")                           # StudUV v1 -> TEXCOORD_0
    uvl.data.foreach_set("uv", [x for uvs in geo.uv for uv in uvs for x in uv])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = pivot
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def bbox(obs):
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def check(tid, parts, layers):
    """self-checks: triangles per pair under PAIR_CAP, every part closed-outward (positive signed volume), no wing
    vertex inside the proxy UpperTorso / LowerTorso boxes"""
    bpy.context.view_layer.update()
    for layer in layers:
        n = sum(tris(p["ob"]) for p in parts if p["layer"] == layer)
        assert n <= PAIR_CAP, "%s %s pair has %d tris > %d" % (tid, layer, n, PAIR_CAP)
    for p in parts:
        # signed volume of every piece (vertex island) about its own centroid: > 0 means its faces point outward; it
        # stays > 0 for the overlays that have no front cap (flat islands, the T6 nebula pixel grids, sit at ~0)
        me = p["ob"].data
        par = list(range(len(me.vertices)))
        def root(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for f in me.polygons:
            for i in f.vertices[1:]:
                par[root(i)] = root(f.vertices[0])
        isl = {}
        for f in me.polygons:
            isl.setdefault(root(f.vertices[0]), []).append(f)
        for fs in isl.values():
            ids = {i for f in fs for i in f.vertices}
            c = sum((me.vertices[i].co for i in ids), Vector()) / len(ids)
            vol = 0.0
            for f in fs:
                vs = [me.vertices[i].co - c for i in f.vertices]
                for i in range(1, len(vs) - 1):
                    vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
            assert vol > -1e-5, "%s %s has an inward piece (signed volume %.5f)" % (tid, p["name"], vol)
    boxes = [(UT, Vector((1.0, 0.5, 0.8))), (UT + Vector((0, 0, -1.0)), Vector((1.0, 0.5, 0.2)))]
    hit = 0
    for p in parts:
        if p["kind"] == "segment" or p["kind"] == "glow" and p["layer"]:
            for v in p["ob"].data.vertices:
                w = p["ob"].matrix_world @ v.co
                hit += any(all(abs(w[i] - c[i]) < h[i] - 0.02 for i in range(3)) for c, h in boxes)
    assert hit == 0, "%s: %d wing vertices inside the torso" % (tid, hit)
    print("CHECK", tid, "pairs", {l: sum(tris(p["ob"]) for p in parts if p["layer"] == l) for l in layers},
          "volumes ok, torso clear")


def build(tid):
    cfg = TIERS[tid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rmps = ramps_for(cfg)
    k = K_V4.get(tid) or fit_k(cfg)
    geos, piv = {}, {}
    layers = ["Top", "Bottom"] + (["Mid"] if "Mid" in cfg.get("layers", {}) else [])
    for layer in layers:
        build_wing(cfg, rmps, layer, "L", k, geos, piv)
    for key in [kk for kk in geos if kk[2] == "L"]:
        geos[(key[0], key[1], "R", key[3])] = mirror_geo(geos[key])
    for (layer, seg, side) in list(piv):
        if side == "L":
            p = piv[(layer, seg, side)]
            piv[(layer, seg, "R")] = Vector((-p.x, p.y, p.z))
    extras, ext_dirs = {}, {}
    if tid == "AeroJets":
        ext_dirs = build_thrusters(cfg, rmps, extras)
    if tid == "LunarShards":
        ext_dirs = build_ring(cfg, rmps, extras)
    if cfg.get("extra"):
        ext_dirs = cfg["extra"](cfg, rmps, extras)
    mat = vc_material()
    objs, parts = [], []
    order = [(layer, seg, side) for layer in layers for side in ("L", "R") for seg in ("Inner", "Outer")]
    for layer, seg, side in order:
        name = layer + seg + side
        pv = piv[(layer, seg, side)]
        ob = make_obj(name, geos[(layer, seg, side, False)], pv, mat)
        objs.append(ob)
        parts.append(dict(ob=ob, name=name, parent=None if seg == "Inner" else layer + "Inner" + side, kind="segment",
                          side=side, layer=layer))
        # the segment's Glow, then one <name>Glow<Class> per named glow class (Day 18)
        for gc in sorted((kk[3] for kk in geos if kk[:3] == (layer, seg, side) and kk[3]),
                         key=lambda g: (g is not True, str(g))):
            if not geos[(layer, seg, side, gc)].f:
                continue
            gname = name + "Glow" + ("" if gc is True else gc)
            go = make_obj(gname, geos[(layer, seg, side, gc)], pv, mat)        # glow pivot = its segment's pivot
            objs.append(go)
            parts.append(dict(ob=go, name=gname, parent=name, kind="glow", side=side, layer=layer,
                              glow_color=list(cfg["glow"][(layer, seg) if gc is True else gc])))
    for name, (g, c, parent, kind) in extras.items():
        ob = make_obj(name, g, c, mat)
        objs.append(ob)
        e = dict(ob=ob, name=name, parent=parent, kind=kind, side=("L" if name[8] == "1" else "R")
                 if name.startswith("Thruster") else None, layer=None)
        if kind == "glow":
            e["glow_color"] = list(cfg["glow"][(parent.rstrip("12") if parent.startswith("Thruster") else parent, None)])
        if name in ext_dirs:
            e["exhaust_dir_torso" if name.startswith("Thruster") else "spin_axis_torso"] = ext_dirs[name]
        parts.append(e)
    check(tid, parts, layers)
    # export
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, tid + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
              export_normals=True, export_texcoords=True, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    top = [p["ob"] for p in parts if p["layer"] == "Top"]
    mn, mx = bbox(top)
    jparts = []
    for p in parts:
        o = p["ob"]
        bmn, bmx = bbox([o])
        cen, size = (bmn + bmx) / 2, bmx - bmn
        d = dict(name=p["name"], parent=p["parent"], kind=p["kind"], side=p["side"], layer=p["layer"],
                 pivot_torso=to_torso(o.location), bbox_center_torso=to_torso(cen),
                 bbox_size_torso=[round(size.x, 3), round(size.z, 3), round(size.y, 3)], tris=tris(o))
        for key in ("glow_color", "exhaust_dir_torso", "spin_axis_torso"):
            if key in p:
                d[key] = p[key]
        jparts.append(d)
    info = dict(
        id=tid, tier=cfg["tier"],
        origin_note=("Blender origin = the wing Root, the Day 2 attach point CFrame.new(0, 0.45, 0.62) in UpperTorso space "
                     "(tools/gates/build_wings.luau ATTACH, stored as the template's AttachCFrame), i.e. upper back, 0.12 "
                     "studs behind the torso's back face. Axis map Blender (x, y, z) -> torso (-x, z, y) (tools/"
                     "wing_tiers_swap.py, measured on the spike 8 avatar). Every *_torso value is Root-relative in "
                     "UpperTorso axes (+X right, +Y up, +Z back); add attach_torso for UpperTorso-relative. Objects carry "
                     "no rotation or scale. Roblox's GLB import centres each MeshPart on its bounding box, so place a part "
                     "at Root * CFrame.new(bbox_center_torso) and put its Motor6D joint at pivot_torso. Joints: Inner "
                     "pivot = shoulder root, Outer pivot = the wrist on the leading edge, glows share their parent "
                     "segment's pivot (weld them), extras pivot at their own centre. Colours are vertex colours: set "
                     "MeshPart.Color white for segments and extras; glows carry white vertex colour, so set Color = "
                     "glow_color and Material = Neon."),
        attach_torso=ATTACH, axes="Blender +X = character's left, -Y = front, +Z up; GLB exported +Y up; 1 m = 1 stud",
        tris_total=sum(tris(p["ob"]) for p in parts), tris_top_pair=sum(tris(o) for o in top),
        span=round(mx.x - mn.x, 3), scale_k=round(k, 4), parts=jparts)
    with open(os.path.join(OUT, tid + ".json"), "w") as fh:
        json.dump(info, fh, indent=2)
    bpy.context.preferences.filepaths.save_version = 0          # no .blend1 backups next to the exports
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, tid + ".blend"), compress=True)
    print("TIER", tid, "tris", info["tris_total"], "top pair", info["tris_top_pair"], "span", info["span"])
    return info, parts


# ------------------------------------------------------------------------------------------------ renders

VIEWS = {"back": (0, 1, 0.16), "back34": (0.78, 0.82, 0.42), "side": (1, 0.04, 0.1), "top": (0.0, 0.42, 1.0),
         "front": (0, -1, 0.05), "front34": (0.6, -0.8, 0.12)}


def render_setup(parts, cfg):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeBackground")
    sky.inputs[0].default_value = (0.40, 0.67, 0.95, 1)          # light sky behind the model (camera rays only)
    bg.inputs[0].default_value = (0.36, 0.38, 0.44, 1)            # neutral ambient for the lighting
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1])
    nt.links.new(sky.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])
    for nm, e, dv in (("key", 3.2, (-0.3, -0.75, -0.62)), ("fill", 1.0, (0.35, 0.7, -0.45)), ("top", 0.7, (0, 0.1, -1))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = e
        ld.angle = math.radians(5)
        lo = bpy.data.objects.new(nm, ld)
        lo.rotation_euler = Vector(dv).normalized().to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
    # the exported vc material holds sRGB values: decode them for the preview, glows get an emissive look
    vm = bpy.data.materials["vc"]
    nt = vm.node_tree
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs[1].default_value = 2.2
    nt.links.new([n for n in nt.nodes if n.type == "VERTEX_COLOR"][0].outputs["Color"], gm.inputs[0])
    # StudUV preview: vertex colour x StudRelief.png through the UVs (render only; the exported vc has no image)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(STUD_TEX)
    tx.interpolation = "Cubic"
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    nt.links.new(uvn.outputs["UV"], tx.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    nt.links.new(gm.outputs[0], mul.inputs[0])
    nt.links.new(tx.outputs["Color"], mul.inputs[1])
    nt.links.new(mul.outputs["Vector"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    for p in parts:
        if p["kind"] == "glow":
            c = [(v / 255.0) ** 2.2 for v in p["glow_color"]]
            m = bpy.data.materials.new(p["name"] + "_glow")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = c + [1]
            b.inputs["Emission Color"].default_value = c + [1]
            b.inputs["Emission Strength"].default_value = 1.4
            p["ob"].data.materials[0] = m
    sc.use_nodes = True
    ct = sc.node_tree
    for n in list(ct.nodes):
        ct.nodes.remove(n)
    rl = ct.nodes.new("CompositorNodeRLayers")
    co = ct.nodes.new("CompositorNodeComposite")
    try:
        gl = ct.nodes.new("CompositorNodeGlare")
        gl.glare_type = "FOG_GLOW"
        gl.threshold = 1.0
        gl.size = 7
        ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ct.links.new(gl.outputs["Image"], co.inputs["Image"])
    except Exception:
        ct.links.new(rl.outputs["Image"], co.inputs["Image"])
    return proxy()


def proxy():
    """plain blocky R15-sized humanoid (5.2 studs), UpperTorso centred at UT; not exported"""
    obs = []
    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = [(v / 255) ** 2.2 for v in rgb] + [1]
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
        return m
    shirt, skin, legs = mat("p_shirt", (84, 112, 168)), mat("p_skin", (238, 214, 172)), mat("p_legs", (56, 64, 92))
    for nm, off, sc, m in (("UT", (0, 0, 0), (2.0, 1.0, 1.6), shirt), ("LT", (0, 0, -1.0), (2.0, 1.0, 0.4), shirt),
                           ("LL", (0.5, 0, -2.2), (0.98, 1.0, 2.0), legs), ("RL", (-0.5, 0, -2.2), (0.98, 1.0, 2.0), legs),
                           ("LA", (1.5, 0, -0.2), (1.0, 1.0, 2.0), skin), ("RA", (-1.5, 0, -0.2), (1.0, 1.0, 2.0), skin),
                           ("Head", (0, 0, 1.4), (1.2, 1.2, 1.2), skin)):
        me = bpy.data.meshes.new("proxy_" + nm)
        hx, hy, hz = sc[0] / 2, sc[1] / 2, sc[2] / 2
        vs = [(x * hx, y * hy, z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        o = bpy.data.objects.new("proxy_" + nm, me)
        o.location = UT + Vector(off)
        bpy.context.scene.collection.objects.link(o)
        obs.append(o)
    return obs


def shoot(path, view, obs, size=640, scale=None):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    sc.render.resolution_x = sc.render.resolution_y = size
    d = Vector(VIEWS[view]).normalized()
    cam = sc.camera
    if cam is None:
        cd = bpy.data.cameras.new("cam")
        cd.type = "ORTHO"
        cam = bpy.data.objects.new("cam", cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
    q = (-d).to_track_quat("-Z", "Y")
    rx, ry = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    pts = [o.matrix_world @ v.co for o in obs if not o.hide_render for v in o.data.vertices]
    xs, ys = [p.dot(rx) for p in pts], [p.dot(ry) for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    # Day 18: a fixed scale (hero, flex) widens to the fit when a tall tier would clip; tiers that fit are unchanged
    cam.data.ortho_scale = max(scale or 0.0, max(max(xs) - min(xs), max(ys) - min(ys)) * 1.08)
    cam.location = rx * cx + ry * cy + d * 60
    cam.rotation_euler = q.to_euler()
    cam.data.clip_end = 200
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def load_px(p):
    im = bpy.data.images.load(p)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    arr = a.reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return arr


def grid_sheet(rows, out, fmt="PNG"):
    """rows: list of lists of PNG paths (Blender pixel rows run bottom-up, so stack rows top-first reversed)"""
    strips = [np.concatenate([load_px(p) for p in r], axis=1) for r in rows]
    wmax = max(s.shape[1] for s in strips)
    strips = [np.pad(s, ((0, 0), (0, wmax - s.shape[1]), (0, 0)), constant_values=1.0) for s in strips]
    arr = np.concatenate(list(reversed(strips)), axis=0)
    im = bpy.data.images.new("sheet", arr.shape[1], arr.shape[0], alpha=True)
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw = out
    im.file_format = fmt
    im.save()
    bpy.data.images.remove(im)


def render_tier(tid, parts):
    cfg = TIERS[tid]
    os.makedirs(QA, exist_ok=True)
    tmp = os.path.join(QA, "_tmp")
    hero = os.path.join(QA, "_hero")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(hero, exist_ok=True)
    dummy = render_setup(parts, cfg)
    obs = [p["ob"] for p in parts] + dummy
    v = {name: shoot(os.path.join(tmp, "%s_%s.png" % (tid, name)), name, obs) for name in VIEWS}
    grid_sheet([[v["back"], v["back34"], v["front"]], [v["side"], v["top"], v["front34"]]], os.path.join(QA, tid + "_views.png"))
    shoot(os.path.join(hero, tid + ".png"), "back34", obs, size=640, scale=16.0)
    # flex: Outer segments (and their glows) about their wrist pivots, on the flap axis (Blender Y = torso Z)
    cols = []
    for ang in (0, 25, -35):
        for p in parts:
            o = p["ob"]
            seg = p["name"] if p["kind"] == "segment" else (p["parent"] or "")
            if "Outer" in seg:
                sx = 1 if seg.endswith("L") else -1
                o.rotation_euler = (0, -sx * math.radians(ang), 0)
        cols.append([shoot(os.path.join(tmp, "%s_flex%d_%s.png" % (tid, ang, vw)), vw, obs, size=560,
                           scale=max(16.0, cfg["span"] * 1.2))       # Day 17: wide tiers no longer clip the frame
                     for vw in ("back", "back34")])
    for p in parts:
        p["ob"].rotation_euler = (0, 0, 0)
    grid_sheet([[c[0] for c in cols], [c[1] for c in cols]], os.path.join(QA, tid + "_flex.png"))
    shutil.rmtree(tmp, ignore_errors=True)                        # single shots live only in the sheets


def tiers_sheet():
    hero = os.path.join(QA, "_hero")
    paths = [os.path.join(hero, t + ".png") for t in IDS]
    if all(os.path.exists(p) for p in paths):
        grid_sheet([paths[i:i + 3] for i in range(0, len(paths), 3)], os.path.join(QA, "tiers_back.jpg"), fmt="JPEG")
        print("SHEET", os.path.join(QA, "tiers_back.jpg"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = [a for a in argv if a in TIERS] or IDS
    for tid in ids:
        info, parts = build(tid)
        if "norender" not in argv:
            render_tier(tid, parts)
    if "norender" not in argv:
        tiers_sheet()


if __name__ == "__main__":
    main()
