"""StarclawCrab in the MIX look: arms and legs of cubes, a castle of square towers with stepped roofs, brick courses and lit windows; the star claw keeps its shape"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
LEAN = 3
A = np.array
LIGHT = (90, 236, 255)
STONE = ((168, 128, 134), (232, 206, 190), (255, 244, 230))
ROOF = ((116, 22, 52), (206, 48, 62), (255, 120, 104))
Z0 = 2.70
TOWERS = ((1.10, -.82, Z0 - .05, .40, 1.05, .85, ((0, -1), (1, 0))), (-1.10, -.82, Z0 - .05, .40, 1.05, .85, ((0, -1), (-1, 0))), (1.08, 1.02, Z0 - .10, .42, 1.50, 1.0, ((1, 0), (0, 1))),
          (-1.08, 1.02, Z0 - .10, .42, 1.20, 0, ((-1, 0), (0, 1))), (0, .22, Z0 + .3, .62, 2.05, 0, ((0, -1), (1, 0), (-1, 0), (0, 1))), (.10, .30, Z0 + 2.55, .34, .62, 1.05, ((0, -1), (0, 1))))


def bar(a, z, side, w, h, cols, k=1.0, e=.05):
    """a hewn beam from a to z that lies as the limb lies; w, h = half its width and height, k = how wide it is at z. Light from above; plates have the kit's cut
    corners, what lies under them (HIDE) only four"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    s = X.unit(A(side, float) - d * (A(side, float) @ d))
    u = np.cross(s, d) * (1 if np.cross(s, d)[2] >= 0 else -1)
    e = min(e, .2 * np.linalg.norm(z - a))
    n = 4 if cols[1] in UNDER else 8
    ro = lambda p, q: X.ring_of(4, p, s, u, w * q * 2 ** .5, h * q * 2 ** .5) if n == 4 else X.square(p, s, u, w * q, h * q, .30 * min(w, h) * q)      # noqa: E731
    skin = X.rings([ro(a, 1 - e / w), ro(a + d * e, 1), ro(z - d * e, k), ro(z, k - e / w)], [(255, 255, 255)])
    lo, m, hi = X.tones(cols)
    skin.c = [X.lighter(X.F.ramp([(0, lo), (.55, m), (1, hi)], .55 + .45 * float(X.F.normal(q)[2])), .14 if i // n % 2 == 0 and i < 3 * n else 0) for i, q in enumerate(skin.q)]
    return skin


def skinless(b, part):
    """the carved skin of a part goes, everything that sits on it stays"""
    p = b.pet.parts[part]
    ok = [i for i, u in enumerate(p.uvs) if not u]
    p.faces, p.cols, p.uvs, p.sign = [p.faces[i] for i in ok], [p.cols[i] for i in ok], [False] * len(ok), [False] * len(ok)


def bare_limb(b, part, keep=lambda m, c: False):
    """the carved limb goes, what keep(middle, colour) names stays"""
    p = b.pet.parts[part]
    p.uvs = [False] * len(p.uvs)
    X.drop(b, part, lambda m, c: not keep(m, c))


def leg(b, tag, hip, knee, foot, r, hide, plate, spike):
    """a jointed leg of blocks: a thigh under a plate, a square knee, a shin in two steps with a greave and two spikes; the carved claws stay"""
    h, k, f = (A(q, float) for q in (hip, knee, foot))
    d, q = X.unit(k - h), X.unit(f - k)
    side = X.unit(np.cross(d, (0, 0, 1)))
    up = np.cross(side, d) * np.sign(np.cross(side, d)[2])
    long, low = np.linalg.norm(k - h), np.linalg.norm(f - k)
    b.put("Leg" + tag, bar(h - d * .1, k - d * r * .3, side, r * .84, r * .84, hide, .86), bar(h + d * long * .16 + up * r * .80, k - d * r * .55 + up * r * .74, side, r * 1.04, r * .42, plate, .84), studs=False)
    out = np.cross(side, q)
    out = out * np.sign(out @ d)
    b.put("Shin" + tag, bar(k - q * r * .80, k + q * r * .80, side, r * .98, r * .98, plate), bar(k + q * r * .7, k + q * low * .52, side, r * .74, r * .74, hide, .92),
          bar(k + q * low * .48, k + q * low * .90, side, r * .54, r * .54, hide, .84), bar(k + q * r * .95 + out * r * .70, k + q * low * .46 + out * r * .64, side, r * .62, r * .30, plate, .80), studs=False)
    for t, z in ((.58, 1.0), (.74, .75)):
        o = k + q * low * t + out * r * .45
        w = X.unit(out + q * .9)
        x = np.cross(w, side)
        b.put("Shin" + tag, X.rings([X.ring_of(4, o + w * r * z * a, side, x, r * z * c) for a, c in ((-.2, .46), (.5, .40), (1.75, .05))], [X.lighter(spike, -.18), spike]), studs=False)


def hock(b, n, knee, heel, foot, r0, r1, cols, up=.42):
    """the shin of a hoofed hind leg in two slanted blocks (stairs of cubes look ragged there): down to the heel, then upright to the hoof -> the box for a cuff"""
    k, h, f = A(knee, float), A(heel, float), A((*foot, 0)[:3], float) + (0, .06, up)
    side = A((1.0, 0, 0))
    skinless(b, n)
    d, q = X.unit(h - k), X.unit(f - h)
    b.put(n, bar(k - d * r0 * .7, h + d * r1 * .55, side, r0, r0 * 1.12, cols, r1 * 1.12 / r0), bar(h - q * r1 * .9, f, side, r1 * 1.08, r1 * 1.12, cols, .96), studs=False)
    at = lambda z: h + (f - h) * (z - h[2]) / (f[2] - h[2])                                                      # noqa: E731

    def box(z0, z1):
        y = sorted((at(z0)[1], at(z1)[1]))
        return A((at(z0)[0] - r1 * 1.08, y[0] - r1 * 1.12, z0)), A((at(z0)[0] + r1 * 1.08, y[1] + r1 * 1.12, z1))
    return box


def shank(b, n, knee, heel, foot, r, cols, lift=0.0, long=2.0, toe=.2):
    """the lower leg of a bird in blocks: a square knee, two shafts, a foot with four square toes; the carved claws stay. r = half its width at knee, heel and foot"""
    k, h, f = A(knee, float), A(heel, float), A((foot[0], foot[1], lift), float)
    x, z = A((1.0, 0, 0)), A((0, 0, 1.0))
    skinless(b, n)
    d, top = X.unit(h - k), f + z * toe * 1.5
    q = X.unit(top - h)
    got = [bar(k - d * r[0] * .95, k + d * r[0] * .95, x, r[0], r[0], cols), bar(k, h + d * r[1] * .6, x, r[1] * 1.05, r[1] * 1.05, cols), bar(h - q * r[1] * .8, top, x, r[2] * 1.15, r[2] * 1.15, cols),
           bar(f + (0, .32, toe * .95), f + (0, -.36, toe * .95), x, toe * 1.75, toe * .90, cols)]
    for a, m in ((-30, .92), (0, 1), (30, .92), (180, .55)):
        w = A((np.sin(np.radians(a)), -np.cos(np.radians(a)), 0))
        got.append(bar(f + w * .12 + z * toe * .88, f + w * (long * .5 * m + .06) + z * toe * .80, np.cross(w, z), toe * .82, toe * .78, cols, .90))
    b.put(n, *got, studs=False)


def lamp(at, out, r, light, metal="gold", up=(0, 0, 1), long=1.15):
    """a light behind a plain six-sided rim -> (rim, light). The claws of X.jewel would cut a lit stone into a cross"""
    d, m, l = X.tones(metal)
    o = X.unit(out)
    x = X.unit(np.cross(up, o)) if abs(X.unit(up) @ o) < .95 else A((1.0, 0, 0))
    y = np.cross(o, x)
    ro = lambda k, z: X.ring_of(6, A(at, float) + o * z * r, x, y, r * k, r * k * long, turn=0)                  # noqa: E731
    return X.rings([ro(1.45, -.6), ro(1.45, .12), ro(1.30, .34), ro(1.0, .30), ro(1.0, -.6)], [m, l, m, d, d], loop=True), X.rings([ro(1.02, -.4), ro(1.0, .16), ro(.62, .42)], [light])


def nose(b, B, colour, **k):
    """X.nose, and the nostrils that the step had set there go first"""
    g = B.snout
    if g:
        X.drop(b, "Head", lambda m, c: (lambda q: abs(q[1] - g["y0"]) < .7 * B.h and g["x0"] < q[0] < g["x1"] and q[2] > g["z0"] + .42 * (g["z1"] - g["z0"]))(B.into(m)))
        X.nose(b, B, "Head", colour, **k)


HIDE, PLATE, BONE = ((92, 14, 40), (186, 30, 44), (236, 70, 60)), ((150, 20, 46), (236, 62, 50), (255, 138, 96)), (236, 206, 190)
UNDER = [HIDE[1]]
LEGS = (("F", (1.55, -.55, 1.55), (2.75, -.62, 2.55), (3.35, -1.05, 0), .32), ("H", (1.10, 1.10, 1.50), (2.05, 2.05, 2.30), (2.60, 2.95, 0), .30), ("M", (1.55, .35, 1.50), (2.90, .72, 2.60), (3.65, .95, 0), .32))
pale = lambda m, c: c[0] < 1.7 * c[1]                                                                            # noqa: E731
gate = lambda m: abs(m[0]) < .5 and m[1] < -.90 and m[2] < Z0 + .9                                               # noqa: E731
gem_ = lambda m: any(np.linalg.norm(m - A(p)) < .75 for p in ((1.75, .2, 2.9), (-1.75, -.3, 2.9), (.55, 1.75, 2.5)))      # noqa: E731


def before(b):
    X.drop(b, "Body", lambda m, c: m[2] > Z0 - .15 and abs(m[0]) < 1.7 and -1.35 < m[1] < 1.6 and not gate(m) and not gem_(m))
    X.drop(b, "BodyGlow", lambda m, c: m[2] > Z0 + .15 and not gate(m) and not any(abs(m[0] - t[0]) < .1 and abs(m[1] - t[1]) < .1 and m[2] > t[2] + t[4] + t[5] for t in TOWERS if t[5]))
    bare_limb(b, "ArmL", lambda m, c: pale(m, c) or m[2] > 2.9)
    bare_limb(b, "ArmR", lambda m, c: pale(m, c) or m[1] < -3.75)
    for tag, *_ in LEGS:
        for s in "LR":
            bare_limb(b, "Leg" + tag + s)
            bare_limb(b, "Shin" + tag + s, pale)


def block(at, half, cols, top=1.0, cut=.16):
    """a hewn stone: eight-cornered, a lighter upper edge"""
    d, m, l = X.tones(cols)
    x, y, z = half
    U, V, W = np.eye(3)
    small = max(half) < .30                                 # a brick, a merlon: four corners are enough
    ro = lambda h, k: X.ring_of(4, A(at, float) + W * h, U, V, x * k * 2 ** .5, y * k * 2 ** .5) if small else X.square(A(at, float) + W * h, U, V, x * k, y * k, cut * min(x, y))      # noqa: E731
    e = min(.05, z * .4)
    return X.rings([ro(-z, 1), ro(z - e, top), ro(z, top * (1 - e / max(x, .1)))], [m, l])


def tower(x, y, z, r, high, roof, windows):
    d, m, l = X.tones(STONE)
    at = lambda h: (x, y, z + h)                                                                                 # noqa: E731
    got = [block(at(-.12), (r * 1.18, r * 1.18, .38), (d, X.F.mix(d, m, .55), m)), block(at(high * .5 + .1), (r * .94, r * .94, high * .5 - .06), STONE),
           block(at(high + .10), (r * 1.10, r * 1.10, .06), (d, d, m)), block(at(high + .24), (r * 1.22, r * 1.22, .10), STONE)]
    q = r * .27
    for a in (-1, 0, 1):
        for c in (-1, 0, 1):
            if (a or c) and not (roof and (not a or not c)):
                got.append(block((x + a * (r * 1.22 - q), y + c * (r * 1.22 - q), z + high + .44), (q, q, .12), STONE, .92))
    light = []
    for a, c in windows:                                    # a frame, a sill, the light
        o, s = A((a, c, 0), float), A((-c, a, 0), float)
        w = r * .94
        p = A(at(high * .58)) + o * w
        half = lambda k, t, h: np.abs(s) * r * k + np.abs(o) * t + A((0, 0, h))                                  # noqa: E731
        got += [block(p, half(.36, .035, high * .20), ((90, 40, 60), (130, 62, 76), (190, 120, 120))), block(p - (0, 0, high * .20), half(.46, .07, .04), STONE)]
        light.append(block(p + o * .02, half(.22, .04, high * .14), (LIGHT, LIGHT, LIGHT)))
        for t, h in ((-.62, .28), (.60, .42), (-.58, .88)):       # single bricks that stand out
            got.append(block(A(at(high * h)) + o * w + s * r * t, half(.22, .03, .06), (d, X.F.mix(m, d, .30), m)))
    if roof:
        k = 0
        for h, g in ((.26, 1.0), (.26, .72), (.26, .46), (.22, .22)):
            got.append(block(at(high + .32 + (k + h / 2) * roof), (r * g, r * g, h * roof / 2), ROOF, .90))
            k += h
    return got, light


def dress(b, M):
    for h, k, c in ((-.12, 1.10, (STONE[0], X.F.mix(A(STONE[0], float), A(STONE[1], float), .5), STONE[1])), (.40, 1.0, STONE)):
        b.put("Body", block((0, .12, Z0 + h), (1.12 * k, .98 * k, .34), c), studs=False)
    for t in np.linspace(-.5, .5, 3):
        for y in (-1, 1):
            b.put("Body", block((t * 1.12, y * .90 + .12, Z0 + .84), (.12, .09, .12), STONE), block((y * 1.03, t * .98 + .12, Z0 + .84), (.09, .12, .12), STONE), studs=False)
    for x, y, z in ((.66, -1, .42), (-.70, -1, .30), (.52, -1, .10), (-.52, -1, .56), (.3, 1, .44), (-.36, 1, .16)):
        b.put("Body", block((x, y * .99 + .12, Z0 + z), (.16, .04, .07), (STONE[0], X.F.mix(A(STONE[1], float), A(STONE[0], float), .3), STONE[1])), studs=False)
    for t in TOWERS:
        got, light = tower(*t)
        b.put("Body", *got, studs=False)
        b.put("BodyGlow", *light, studs=False)
    for tag, h, k, f, r in LEGS:
        for m, s in ((1, "L"), (-1, "R")):
            leg(b, tag + s, *(A(q) * (m, 1, 1) for q in (h, k, f)), r, HIDE, PLATE, BONE)
    for part, sh, el, wr, q in (("ArmL", (1.55, -1.05, 1.95), (3.05, -1.75, 1.75), (3.05, -2.25, 3.0), .50), ("ArmR", (-1.52, -1.10, 1.80), (-2.75, -1.95, 1.95), (-2.30, -2.95, 1.45), .42)):
        sh, el, wr = A(sh), A(el), A(wr)
        d, g = X.unit(el - sh), X.unit(wr - el)
        side = X.unit(np.cross(d, (0, 0, 1)))
        out = X.unit(A((.2 * np.sign(sh[0]), -1, .35))) if part == "ArmL" else A((0, 0, 1.0))
        flat = X.unit(np.cross(g, out))
        b.put(part, bar(sh, el, side, q * .84, q * .84, HIDE), bar(sh + d * .35 + (0, 0, q * .8), el - d * .35 + (0, 0, q * .8), side, q * 1.0, q * .40, PLATE), bar(el - d * q * 1.05, el + d * q * 1.05, side, q * 1.04, q * 1.04, PLATE),
              bar(el + g * .1, wr, flat, q * .88, q * .88, HIDE), bar(el + g * q * 1.15 + out * q * .7, wr - g * .12 + out * q * .7, flat, q * .98, q * .42, PLATE), studs=False)
        b.put(part, *[X.stud(el + side * e * q * 1.04, side * e, q * .34, (BONE, BONE, (255, 244, 230)), 6) for e in (-1, 1)], studs=False)
    d = X.unit(A((.34, -1, -.04)))                          # the hand of the long claw, a knuckle guard on it
    wr, side = A((-2.30, -2.95, 1.45)), X.unit(np.cross(d, (0, 0, 1)))
    b.put("ArmR", bar(wr - d * .1, wr + d * .98, side, .42, .50, PLATE, .84), bar(wr + d * .1 + (0, 0, .50), wr + d * .8 + (0, 0, .46), side, .30, .14, HIDE), studs=False)
