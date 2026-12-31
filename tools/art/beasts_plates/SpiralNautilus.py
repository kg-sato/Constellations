"""SpiralNautilus of plates (docs/VOXEL_LOOK.md, 8h): the shell is a spiral of growing plates with one band of light that turns with it; an orange hood of three plates over the head, a beak, five short arms and two
long ones with a hook.    python tools/art/beasts_plates/SpiralNautilus.py"""
import numpy as np
from _plates import A, Line, Pet, along, frame, turn, unit

VIEW, HEAD = 48, ((-.12, -1.0, 3.0), 1.9)
POSES = {"swim": {"Body": (8, 0, 0), "Head": (-6, 0, 6), "Tentacle6": (12, 0, 10), "Tentacle7": (12, 0, -10), "Tentacle1": (0, 0, -14), "Tentacle5": (0, 0, 14), "Tentacle3": (-14, 0, 0), "Jaw": (10, 0, 0)},
         "attack": {"Body": (-10, 0, 0), "Head": (10, 0, 0), "Jaw": (24, 0, 0), "Tentacle6": (-22, 0, 16), "Tentacle7": (-22, 0, -16), "Tentacle2": (-20, 0, 0), "Tentacle4": (-20, 0, 0), "Tentacle1": (-12, 0, -12), "Tentacle5": (-12, 0, 12)}}
TONES = dict(shell=(252, 243, 220), rust=(238, 84, 26), deep=(10, 34, 66), teal=(14, 128, 168), face=(22, 146, 184), brow=(224, 78, 22), hood=(246, 104, 24), under=(250, 158, 46), beak=(98, 46, 112), gold=(255, 186, 44))
LIGHT = (255, 224, 110)
GROW, MIDDLE = 2.2, (1.80, 4.81)                            # how much wider the shell gets with each turn; the middle of its spiral (y, z)


def plates(p, part, line, s, tone, **how):
    """rings() with plates that do not taper: each is one clean box, a step larger or smaller than the one before it, so its faces stay calm. part, tone and all words may be functions of the number of the plate;
    core = the tone in the grooves, or (part, colour) of a light that burns there. -> the size of the last one"""
    of, before, core = lambda v, i: v(i) if callable(v) else v, None, how.pop("core", "deep")                    # noqa: E731
    for i, (u, v) in enumerate(zip(s, s[1:])):
        a, z = line.at(u), line.at(v)
        size, name = A((a[2] + z[2]) / 2, (a[3] + z[3]) / 2), of(part, i)
        words = {k: of(q, i) for k, q in how.items()}
        p.ring(name, (*a[:2], *size), (*z[:2], *size), of(tone, i), core=None, **words)
        if words.get("gap", 1):                             # what one sees in the groove, smaller than both its neighbours
            h, e, dark = words["h"], (.6 + words.get("gap", 1)) * p.h / line.long, of(core, i)
            inner = np.minimum(size, size if before is None else before) - h * 1.25
            if not isinstance(dark, str):
                p.glow[dark[0]], name, dark = tuple(dark[1]), dark[0], "deep"
            p.ring(name, (*line.at(max(0, u - e))[:2], *inner), (*line.at(min(1, u + e))[:2], *inner), dark, h=max(h / 2, .06), core=None, edge=None, gap=0, rc=words.get("rc", .5))
        before = size
    return size


def lay(R):
    """the same frame with its second axis up: a slab in it is a disc that lies flat"""
    return np.stack([R[:, 0], R[:, 2], -R[:, 1]], 1)


def path(points, top):
    """a Line whose back looks to top(place, direction) there"""
    line, x = Line(points), np.linspace(0, 1, 400)
    at = lambda s: A([np.interp(np.clip(s, 0, 1), x, c) for c in line.p.T[:3]])                                 # noqa: E731
    line.up = lambda s: unit(top(at(s), unit(at(s + .01) - at(s - .01))))
    return line


def arm(p, t, points, w, n, top=None, tone="teal", under="under", tip=None, cups=None):
    """an arm from its hinge: points = places from there on, or (degrees from the front to its left, (out, up), ...) for one that lies in an upright plane; w = half as wide as this at its root and at its tip;
    top = where its back looks (upwards); tip = the colour of its last plate; cups = (rim, hollow): one round-cornered sucker on the belly of each plate, as large as the plate allows. -> its end"""
    part, o = "Tentacle%d" % t, p.hinge["Tentacle%d" % t]
    if not np.ndim(points[0]):
        d = A(np.sin(np.radians(points[0])), -np.cos(np.radians(points[0])), 0)
        points, top = [o + d * u + (0, 0, z) for u, z in points[1:]], lambda q, y: np.cross(np.cross(d, (0, 0, 1)), y)
    points = points if np.linalg.norm(points[0] - o) < .3 else [o, *points]
    line, s = path([(*q, r) for q, r in zip(points, np.linspace(*w, len(points)))], top), np.linspace(0, 1, n + 1)
    last = lambda i: tip and i == n - 1                                                                         # noqa: E731
    plates(p, part, line, s, lambda i: tip if last(i) else tone, h=.065, rc=.6, edge=None, dull=.84, shine=.12, core=tone + "*.5", gap=lambda i: int(i > 0),
           band=lambda i: () if last(i) else dict(on="below", wide=.60 if not cups else .78, tone=under, border=tone + "*.6", ends=0, long=1))
    p.joint(part, points[0], w[0] * .95, line.at(0)[1], tone + "*.5")
    for i in range(1, n - bool(tip)) if cups else ():       # none on the first plate, which sits in the body
        q, R, x, _ = line.at((s[i] + s[i + 1]) / 2)
        r = min(x * .62, line.long / n * .42)
        h = r / 3.5
        disc = lambda a, z, k, *o, **m: ([(a, k * h, -k * h, k * h), (z, k * h, -k * h, k * h)], k * h * .55, *o)                # noqa: E731, B023
        c = p.block(part, q - R[:, 2] * x, lay(R), h).slab(*disc(-2 * h, h, 3.5, cups[0]))
        c.slab(*disc(-9, -h, 1.5), cut=True).paint((-1.5 * h, 1.5 * h), (-h, 9), (-1.5 * h, 1.5 * h), cups[1])
    return line.at(1)


def build():
    p = Pet("SpiralNautilus", TONES, .11)
    m = p.mid
    C = A(m, *MIDDLE)
    # the shell: from its heart over the top, down its back and forward below, to the mouth out of which the head looks
    wide = lambda a: 2.6 * GROW ** (-a / 360)                                                                   # noqa: E731    its outer radius at an angle: 0 = behind, 90 = above, -140 = its mouth
    turns = np.arange(652, -141, -36.0)
    line = Line([(m, C[1] + .72 * wide(a) * np.cos(np.radians(a)), C[2] + .72 * wide(a) * np.sin(np.radians(a)), .62 + .19 * wide(a), .285 * wide(a)) for a in turns], lambda s: unit(line.at0(s) - C))
    line.at0 = lambda s: A([np.interp(s, np.linspace(0, 1, 400), c) for c in line.p.T[:3]])
    s, last = line.mark, len(turns) - 1
    for a, z, h in ((0, 12, .11), (12, last, .22)):
        plates(p, "Body", line, s[a:z + 1], lambda i, a=a: "rust" if (last - i - a) % 3 == 1 else "shell", h=h, gap=1 if h < .2 else 2, edge=None, dull=.88, shine=.06, rc=.55)
    for i, (u, v) in enumerate(zip(s, s[1:])):              # the light runs over all plates without a break, in a border of rust
        a, z, h = line.at(u), line.at(v), .11 if i < 12 else .22
        t, w = (a[3] + z[3]) / 2, round((a[2] + z[2]) / 2 / h) * h
        for e in (1, -1):
            for name, k, x in (("Body", .42, .035), ("BodyGlow", .25, .085)):
                p.cuboid(name, a[0], along(a[0], z[0]), (e * (w - .12), -.03, -t * k), (e * (w + x), np.linalg.norm(z[0] - a[0]) + .03, t * k), "rust", LIGHT if k < .4 else None)
    for r, x, name in ((.44, .93, "Body"), (.30, 1.03, "BodyGlow")):
        disc = [(r * np.cos(q), r * np.sin(q)) for q in np.arange(8) * np.pi / 4 + .39]
        (p.block(name, C, None, .10) if name == "Body" else p.light(name, LIGHT, C, None, .10)).outline((-x, x), disc, "rust")
    # the head in the mouth of the shell, its hood in three plates
    b = p.block("Head", (m, 0, 3.0), None, .10)
    b.box((-1.21, 1.21), (-.44, 1.2), (-.88, 1.0), .2, "teal").box((-1.10, 1.10), (-1.21, 0), (-.66, .77), 0, "face").box((-.77, .77), (-1.54, 0), (-.66, .55), 0, "face").paint((-9, 9), (-9, 0), (.44, 9), "hood")
    p.eye(b, (m + .99, -1.18, 3.06), (1, -1.25, .02), 1.0, (239, 192, 47), slant=15, brow=3.0, beam=2)
    for y, long, x, z in ((.30, 1.5, 1.42, 4.12), (-.72, .95, 1.22, 3.98), (-1.42, .70, 1.04, 3.76)):
        q = p.block("Head", (m, y, z), turn(x=12), .11)
        q.box((-x, x), (-long / 2, long / 2), (-.33, .33), 0, "hood").box((.22 - x, x - .22), (-long / 2, long / 2), (.3, .44), 0, "hood")
    p.fang("Head", (m, -1.42, 3.40), frame((0, .62, .78), (0, 1, 0)), 1.7, (.80, .90), tones=("beak",) * 4, lean=0, bend=-24, steps=((.34, 1), (.28, .80), (.24, .56), (.16, .34)))
    p.block("Jaw", p.hinge["Jaw"], None, .09).box((-.27, .27), (-.45, .3), (-.27, .09), 0, "beak*.8").box((-.18, .18), (-.72, -.4), (-.27, 0), 0, "beak*.8")
    for t, way, points in ((3, 0, [(0, 0), (.35, -.75), (.95, -1.50), (1.55, -1.75), (2.0, -1.5)]), (4, 42, [(0, 0), (.5, -.55), (1.15, -1.25), (1.75, -1.50), (2.2, -1.25)]), (5, 78, [(0, -.20), (.45, -.60), (1.20, -1.15), (1.90, -1.25), (2.35, -.95)])):
        for t in {t, 6 - t}:
            arm(p, t, [way if t > 2 else -way, *points], (.27, .13), 6, tip="under")
    spots = {}
    for t, e in ((6, 1), (7, -1)):
        o, R, w, _ = arm(p, t, [19 * e, (0, 0), (.70, -1.05), (1.60, -2.05), (2.45, -2.0), (2.95, -1.25)], (.31, .22), 8)
        p.fang("Tentacle%d" % t, o - R[:, 1] * .05, frame(-R[:, 1], -R[:, 2]), 1.0, (.40, .44), tones=("gold",), lean=0, bend=24)
        spots["Blade%d" % t] = o + R[:, 1] * .6
    p.speck("HeadGlow"), p.speck("HeadGlow2"), p.speck("Star"), p.speck("StarGlow")
    return p, spots


if __name__ == "__main__":
    pet, moved = build()
    pet.save(moved)
