"""AngelCapybara (Divine): the guardian. Broad and calm like a mountain, a kind face, a gold laurel and a halo, great white wings in gold armour. It is the friendly face of the loading screen.

MOVE: closes its eyes and bows its head (0.0 to 0.6 s), opens its wings to their full width (0.6 to 1.3 s), holds while the halo turns faster, looks up and folds them again (1.6 to 2.4 s).
EFFECT: at 1.0 s warm gold rays fan out behind Halo, white and gold feathers sail down from WingL and WingR, a soft ring of light runs over the ground."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, window
from beasts import _face as H
from beasts import _gear as G
from beasts import _hair as W

COAT, TOP, SHADE, DARK = (178, 118, 72), (206, 146, 92), (122, 74, 48), (74, 44, 36)
CREAM, GOLD, BRASS, WHITE = (246, 220, 180), (255, 204, 70), (214, 138, 34), (255, 253, 246)
LIGHT = (255, 226, 130)
FUR = [(0, SHADE), (.5, COAT), (1, TOP)]
FLIGHT = [(0, (196, 188, 214)), (.35, (242, 238, 246)), (.74, WHITE), (.75, GOLD), (1, (255, 226, 120))]
COVERT = [(0, (206, 196, 214)), (.5, (248, 244, 246)), (1, WHITE)]


def coat(c, n):
    return mix(mix(COAT, TOP, np.clip(n[:, 2] * 1.1, 0, 1)), SHADE, np.clip(-n[:, 2] * .9, 0, 1))


def gold(c, n):
    return mix(BRASS, GOLD, .42 + .58 * n[:, 2] + .12 * np.abs(n[:, 0]))


def plate(at, side, down, out, w, long, thick=.12):
    """a shield-shaped plate of armour: at = its upper edge, side / down / out = its own directions"""
    a, s, d, o = (np.array(q, float) for q in (at, side, down, out))
    return hull([a + s * x * w + d * y * long + o * z * thick for x, y, z in ((-1, 0, -.6), (1, 0, -.6), (-1.02, .55, -.6), (1.02, .55, -.6), (0, 1.08, -.4), (-.78, .08, .7), (.78, .08, .7), (-.76, .50, .8), (.76, .50, .8), (0, .88, .6), (0, .02, 1.1), (0, .55, 1.25))])


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 230), w=1.14, l=1.28, h=.52, toes=3, claw=.55)
    s = 1 if hip[0] > 0 else -1
    b.leg(tag, hip, knee, up.paint(coat), low.paint(coat).mark(F.below(.66), DARK, **F.ROUND))
    b.solid("Shin" + tag, claws, (52, 32, 30))
    k, w = np.array(knee, float), np.array(hock, float)
    d = (w - k) / np.linalg.norm(w - k)                     # a gold cuff with a small wing on it
    c = k * .40 + w * .60
    b.solid("Shin" + tag, [loft([c - d * .24, c, c + d * .24], [r[2] * 1.16, r[2] * 1.32, r[2] * 1.14], 8, (0, -1, 0))], gold)
    for i, (q, z) in enumerate(((.62, .34), (.48, .14), (.34, -.04))):
        o = c + (s * r[2] * 1.18, .05, z * .6)
        b.put("Shin" + tag, W.feather(o, (.25 * s, 1, .55 - .25 * i), q, .11, [(0, CREAM), (1, WHITE)], up=(s, -.2, 0), shape="covert"), studs=False)


def build():
    b = F.Beast("AngelCapybara", "Divine", 7.8, 9.8)

    # ---- body: a barrel on four pillars
    b.part("Body", None, "part", "breathe", (0, .2, 2.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, -1.90, 3.15), (0, -1.30, 3.05), (0, -.4, 2.98), (0, .6, 2.95), (0, 1.5, 2.92), (0, 2.2, 2.82), (0, 2.6, 2.65)],
                        [(1.02, .98, 1.05), (1.42, 1.18, 1.30), (1.52, 1.20, 1.34), (1.56, 1.20, 1.32), (1.48, 1.14, 1.22), (1.12, .90, 1.0), (.62, .50, .6)], 9, square=.88),
                   loft([(0, -1.2, 3.3), (0, -1.9, 3.65), (0, -2.3, 3.9)], [1.05, 1.0, .9], 8)], 340, .06, 2, True).paint(coat)
    body.mark([window((0, 0, 0), (-1, 0, 0), [(-3, 0), (3, 0), (3, 2.15), (.2, 1.95), (-3, 2.35)])], CREAM, **F.ROUND)
    b.put("Body", body)
    ruff = [[(0, 2.35, 3.42), (.62, 2.25, 3.25), (1.10, 2.05, 2.75)], [(0, 1.75, 3.95), (.75, 1.65, 3.80), (1.35, 1.50, 3.20)]]
    b.put("Body", W.fur(body, ruff, lambda p, n: np.array((p[0] * .2, .7, -.8)), .82, 3, FUR, "tuft", seed=3, both=True), studs=False)
    # a white cloth with a gold border over the back, under the wings
    back = [window((0, 0, 0), (-1, 0, 0), q) for q in ([(-1.0, 6), (1.35, 6), (1.35, 2.95), (.18, 2.42), (-1.0, 2.95)],)]
    cloth = body.inlay(back, GOLD, .07, slope=.2, **F.ROUND)
    inner = [window((0, 0, 0), (-1, 0, 0), [(-.84, 6), (1.19, 6), (1.19, 3.05), (.18, 2.60), (-.84, 3.05)])]
    cloth.mark(inner, WHITE, **F.ROUND)
    cloth.mark(F.at((0, .18, 3.15), F.star((0, 0, 0), (-1, 0, 0), 4, .42, .13)), GOLD)
    b.put("Body", cloth, studs=False)
    # the breastplate: three shields, a wing on either side, a warm star in the middle
    for x, z, w, l, y in ((.86, 3.45, .50, 1.15, -1.82), (0, 3.45, .66, 1.55, -2.28)):
        for s in (1, -1)[:1 + (x > 0)]:
            b.solid("Body", [plate((x * s, y, z), (1, .55 * s * (x > 0), 0), (0, .18, -1), (.45 * s * (x > 0), -1, -.1), w, l, .16)], gold)
    b.solid("BodyGlow", [gem((0, -2.52, 2.82), (0, -1, 0), 4, .40, .15, .14)], LIGHT)
    for s in (1, -1):
        for i in range(3):
            b.put("Body", W.feather((.30 * s, -2.42 + .05 * i, 2.98 - .16 * i), (s, .52, .42 - .30 * i), .98 - .16 * i, .15, [(0, CREAM), (1, WHITE)], up=(0, -1, .1), shape="covert"), studs=False)

    front, hind = ((.58, .70), .47, .40), ((.60, .84), .48, .38)
    leg(b, "FL", (1.02, -1.30, 2.45), (1.12, -1.38, 1.45), (1.14, -1.48, .80), (1.16, -1.72), front)
    leg(b, "FR", (-1.02, -1.30, 2.45), (-1.12, -1.22, 1.45), (-1.14, -1.25, .80), (-1.16, -1.45), front)
    leg(b, "HL", (.98, 1.60, 2.40), (1.12, 1.30, 1.45), (1.12, 1.95, .85), (1.14, 1.68), hind)
    leg(b, "HR", (-.98, 1.60, 2.40), (-1.12, 1.18, 1.45), (-1.12, 1.78, .85), (-1.14, 1.48), hind)
    for s, tag in ((1, "FL"), (-1, "FR")):                  # shoulder plates, one over the other
        for i in range(3):
            b.solid("Leg" + tag, [plate(((1.42 + .05 * i) * s, -1.30, 2.98 - .36 * i), (0, 1, 0), (.10 * s, 0, -1), (s, 0, .12), .72 - .10 * i, .66, .15)], gold)

    # ---- head: a noble block, calm half-closed eyes, a broad soft muzzle
    P, K = np.array((0, -2.42, 4.18)), 1.52
    h = H.placed(P, K, (2, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, -.05)))
    skull = hull([(.40, .62, .48), (.44, -.36, .58), (.62, .15, .16), (.60, -.42, .10), (.56, .50, -.44), (.52, -.45, -.50)], True)
    muzzle = hull([(.34, -.38, .54), (.30, -1.28, .40), (.38, -1.46, .22), (.46, -1.38, -.06), (.44, -1.36, -.30), (.34, -1.24, -.46), (.54, -.45, -.48), (.24, -1.50, .12)], True)
    pad = both(blob((.24, -1.28, -.08), (.27, .26, .26)), blob((.44, -.42, -.16), (.24, .46, .34)))
    brow = hull([(.22, -.60, .52), (.62, -.48, .42), (.66, -.12, .46), (.34, -.12, .62), (.60, -.56, .32), (.30, -.66, .42)])
    head = F.skin(h(skull, muzzle, *pad, *both(brow)), 440, .045, 2, True).paint(coat)
    head.mark([window(at(0, -1.4, -.06), (0, 1, 0), [(-.60, .10), (-.28, .22), (.28, .22), (.60, .10), (.56, -.52), (-.56, -.52)], size=K, deep=.62)], CREAM, **F.ROUND)
    head.mark([window(at(0, -1.48, .22), (0, 1, .2), [(-.24, .11), (.24, .11), (.17, -.10), (-.17, -.10)], size=K, deep=.4)], DARK, False)
    for q in ([(0, .06), (0, -.13)], [(.0, -.12), (.15, -.20), (.32, -.16), (.42, -.06)]):                          # the mouth: a quiet smile
        head.mark(F.stroke(at(0, -1.45, 0), (0, 1, 0), q, [.045] * (len(q) - 1) + [.02], size=K, deep=.62), DARK, least=.0)
    look = (-.80, .60, -.05)
    eye = at(.56, -.52, .20)
    head.mark([window(eye, look, [(-.21, -.07), (-.15, .09), (.03, .13), (.18, .07), (.21, -.04), (.08, -.12), (-.10, -.13)], size=K, deep=.6)], (60, 34, 30))
    b.part("HeadFace", "Head", "face")
    ball = head.inlay([window(eye, look, [(-.15, -.05), (-.11, .05), (.02, .07), (.13, .04), (.15, -.03), (.05, -.085), (-.07, -.09)], size=K, deep=.6)], (34, 18, 22), .03)
    b.put("HeadFace", ball)
    glint = ball.inlay([window(eye + np.array((0, 0, .04)), look, [(-.075, -.02), (-.075, .045), (-.01, .045), (-.01, -.02)], size=K, deep=.7)], WHITE, .02)
    b.put("HeadFace", glint)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, ball, TOP)
    b.put("Head", W.fur(head, [[at(.56, .20, -.30), at(.50, -.20, -.46)], [at(.62, .25, .02), at(.60, -.05, -.18)]], (0, .8, -.5), .62, 2, FUR, "tuft", seed=6, both=True), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.42, .20, .44), (.60, .16, .34), (.46, .42, .40), (.50, .20, .80), (.72, .20, .72), (.62, .42, .70), (.74, .30, .56)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.52 * s, .28, .42)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(lambda c, n: np.where((n[:, 1] < -.45)[:, None], np.array(CREAM, float), coat(c, n))))
    # ---- the laurel: gold leaves in pairs that meet over the brow
    for i in range(7):
        a = math.radians(14 + 25 * i)
        for s in (1, -1):
            d = np.array((math.sin(a) * s, -math.cos(a), 0))
            t = np.array((math.cos(a) * s, math.sin(a), 0))
            o = np.array((d[0] * .56, .02 + d[1] * .50, .52 + .02 * i))
            for up, out in ((.62, .18), (-.05, .34)):
                w = -t * .80 + d * out + (0, 0, up)
                w = w / np.linalg.norm(w)
                n = np.cross(w, np.cross(d, w))
                p = o + (0, 0, .05)
                sd = np.cross(w, n)
                leaf = hull([p, p + w * .17 + sd * .085, p + w * .17 - sd * .085, p + w * .17 + n * .045, p + w * .17 - n * .03, p + w * .40])
                b.solid("Head", h(leaf), gold)
    band = [np.array((math.sin(q) * .56, .02 - math.cos(q) * .50, 0)) for q in np.linspace(0, 2 * math.pi, 13)[:-1]]
    b.solid("Head", h(hull([p + (0, 0, z) for p in band for z in (.50, .62)])), gold)

    # ---- the halo: a gold ring round a ring of light, with rays
    mid = at(0, .02, 1.42)
    b.part("Halo", "Head", "part", "spin", tuple(mid))
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    n = 16
    for r0, r1, z, name in ((.86, 1.00, .075, "HaloGlow"), (1.00, 1.18, .12, "Halo")):
        for i in range(n):
            g = [2 * math.pi * (i + q) / n for q in (0, 1)]
            b.solid(name, [hull([mid + (math.sin(q) * r, -math.cos(q) * r, y) for q in g for r, y in ((r0, -z * .7), (r0, z * .7), ((r0 + r1) / 2, z), ((r0 + r1) / 2, -z), (r1, -z * .6), (r1, z * .6))])], gold if name == "Halo" else LIGHT)
    for i in range(8):
        q = 2 * math.pi * i / 8
        d = np.array((math.sin(q), -math.cos(q), 0))
        t = np.array((d[1], -d[0], 0))
        long = .46 if i % 2 == 0 else .28
        b.solid("Halo", [hull([mid + d * 1.12 + t * .11 * e + (0, 0, z) for e in (1, -1) for z in (.07, -.07)] + [mid + d * (1.16 + long)])], gold)

    # ---- the wings: white and gold, in armour from the shoulder to the wrist
    w = W.wing((1.0, -.35, 3.95), 5.6, FLIGHT, COVERT, fold=.14, lift=44, pitch=46, size=2, chord=1.08)
    for s, tag in ((1, "L"), (-1, "R")):
        k = np.array((s, 1, 1))
        b.part("Wing" + tag, "Body", "part", "flap", (1.0 * s, -.35, 3.95))
        for q in ("arm", "hand"):
            b.put("Wing" + tag, w[q] if s > 0 else W.mirror(w[q]), studs=False)
        o, e, r, t = np.array((1.0, -.35, 3.95)), w["elbow"], w["wrist"], w["tip"]
        for a, z, count, wide in ((o, e, 2, .60), (e, r, 2, .52), (r, r * .62 + t * .38, 2, .40)):
            d = (z - a) / np.linalg.norm(z - a)
            out = np.array((-.25, -1, .75)) - d * (np.array((-.25, -1, .55)) @ d)
            out /= np.linalg.norm(out)
            side = np.cross(out, d)
            for i in range(count):
                c = a + (z - a) * (i + .02) / count + out * .30
                q = plate(c, side, d, out, wide * (1 - .06 * i), np.linalg.norm(z - a) / count * 1.30, .09)
                b.solid("Wing" + tag, [q if s > 0 else flip(q)], gold)
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.solid("Wing" + tag + "Glow", [gem((r + (-.08, -.52, .20)) * k, (-.25 * s, -1, .4), 4, .34, .13, .13)], LIGHT)
        b.spot("Wing" + tag, t * k, "Wing" + tag)
    b.part("Tail", "Body", "part", "wag", (0, 2.5, 2.95))
    b.put("Tail", W.tail([(0, 2.4, 2.95), (0, 2.75, 3.0), (0, 3.0, 2.85), (0, 3.15, 2.6)], .26, FUR, "brush", rows=())[0], studs=False)

    # ---- the small bird that visits it in the game: hidden in its head until then
    high = 7.75
    top = at(0, .1, .66)
    hide_ = top - (0, 0, .176 * high)
    bird = hull([(x * .30, y, z) for x in (-1, 1) for y, z in ((-.35, -.15), (-.62, -.30), (-.55, -.62), (.15, -.55), (.35, -.90), (-.35, -1.05), (0, -1.12))] + [(0, -.15, 0), (0, -.55, -.02), (0, .85, -.48)])
    beak = hull([(-.08, -.56, -.20), (.08, -.56, -.20), (-.08, -.56, -.36), (.08, -.56, -.36), (0, -.86, -.32)])
    one = b.part("Bird", "Head", "lid", "follow", tuple(hide_))
    b.solid("Bird", [F.move(bird, hide_)], WHITE)
    b.solid("Bird", [F.move(beak, hide_)], GOLD)
    one.offs = [(0, 0, 0)] * len(one.verts)
    for s, tag in ((1, "L"), (-1, "R")):
        p = b.part("BirdWing" + tag, "Head", "lid", "follow", tuple(hide_ + (.33 * s, -.1, -.42)))
        b.solid("BirdWing" + tag, [F.move(hull([(s * x, y, z) for x, y, z in ((.28, -.30, -.40), (.40, -.30, -.42), (.30, .20, -.42), (.42, .60, -.55), (.30, .55, -.58), (.40, -.15, -.80), (.28, -.12, -.80))]), hide_)], (226, 226, 240))
        p.offs = [(0, 0, 0)] * len(p.verts)

    b.spot("Halo", mid, "Halo")
    b.spot("Heart", (0, -2.6, 2.85), "Body")
    b.spot("Head", at(0, .1, .7), "Head")
    # ---- tassels at the points of the cloth, a satchel with a scroll: it carries the messages of the gods
    for s in (1, -1):
        p, o = G.spot(body, (0, .18, 2.9), (0, 1, 0), 100 * s)
        b.put("Body", G.place(G.tassel(.55, WHITE), (p[0] + .10 * s, .18, 2.36), (s, 0, 0)), studs=False)
    p, o = G.spot(body, (0, 1.72, 2.85), (0, 1, 0), 92)
    b.put("Body", G.place(G.satchel(.85), p + o * .06, o), G.strap(body, (0, 1.72, 2.85), (0, 1, 0), .16, G.LEATHER, G.GOLD, .07), studs=False)
    return b
