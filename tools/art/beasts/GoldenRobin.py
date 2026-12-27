"""GoldenRobin (Epic): a golden war hawk that stands like the eagle on a coat of arms. Wings half open and high, talons apart, a breastplate of
gold feathers with molten metal glowing between them, long tail blades.
MOVE: 2.0 s. 0 to .3 it folds its wings (WingL, WingR) round its body like a cloak; .3 to 1.1 it spins upright twice and rises by a third of its height;
1.1 the wings burst open, the breastplate (BodyGlow) flares; 1.5 it lands on both talons; 2.0 rest.
EFFECT: in the spin a spiral of orange embers winds up from Tail; at the opening twelve gold blades fly out in a flat ring from Chest and fade after
.5 s, with one warm flash; two short trails of melted gold from TipL and TipR while the wings open.
The loose blades before the wing tips (BladesL, BladesR) float by themselves; in the spin they fly in close, at the opening they shoot out and come back."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts._trim import band

GOLD, PALE, AMBER = (255, 178, 32), (255, 214, 84), (232, 106, 18)
RUST, DEEP, IRON = (190, 52, 26), (104, 22, 32), (62, 30, 38)
LIGHT, MOUTH = (255, 112, 36), (150, 30, 40)
FLIGHT = [(0, DEEP), (.30, (206, 56, 26)), (.55, (250, 124, 28)), (.80, GOLD), (1, PALE)]
COVER = [(0, (206, 60, 28)), (.45, (250, 142, 30)), (1, (255, 196, 52))]


def plume(c, n):
    return mix(mix(RUST, (236, 104, 34), np.clip(n[:, 2] * .9, 0, 1)), DEEP, np.clip(.05 - n[:, 2], 0, 1) * .8)


def gold(c, n):
    return mix(mix(GOLD, PALE, np.clip(n[:, 2], 0, 1)), AMBER, np.clip(.10 - n[:, 2], 0, 1) * .8)


def build():
    b = F.Beast("GoldenRobin", "Epic", 7.6, 6.5)

    # ---- body: upright, the chest pushed out
    b.part("Body", None, "part", "hover", (0, 0, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, 1.30, 2.40), (0, .90, 2.62), (0, .40, 3.05), (0, .0, 3.60), (0, -.28, 4.20), (0, -.46, 4.80), (0, -.62, 5.20)],
             [(.36, .30), (.70, .60), (.98, .84), (1.10, .92), (1.02, .84), (.74, .66), (.56, .54)], 8, (0, 1, 0), square=.88),
        *both(blob((.46, -.42, 3.95), (.52, .54, .74), (-12, 0, 0)))], 360, .05, 2, True).paint(plume)
    # the molten metal: a field of light in the chest under rows of gold feathers
    field = window((0, -1, 3.85), (0, 1, 0), [(-.78, .92), (0, 1.14), (.78, .92), (.92, .2), (.62, -.80), (0, -1.30), (-.62, -.80), (-.92, .2)])
    for inside in body.cut([field], least=.10):
        b.put("BodyGlow", F.Skin([body.q[i] for i in inside], [body.c[i] for i in inside]))
        inside = set(inside)
        body.q, body.c = [q for i, q in enumerate(body.q) if i not in inside], [c for i, c in enumerate(body.c) if i not in inside]
    whole = F.Skin(body.q + [np.array(q) for q in [[b.pet.parts["BodyGlow"].verts[i] for i in f] for f in b.pet.parts["BodyGlow"].faces]])
    b.put("Body", body)
    comb = H.Comb(whole)
    for z, y0, count, wide, lean in ((2.72, .25, 3, .30, 34), (3.12, .10, 5, .33, 31), (3.54, .0, 6, .36, 27), (3.98, -.10, 7, .36, 24), (4.42, -.25, 6, .35, 26), (4.84, -.42, 5, .31, 30)):
        for i in range(count):
            a = math.radians((i - (count - 1) / 2) * lean)
            p = comb.out((0, y0, z), (math.sin(a), -math.cos(a), 0))
            n = comb.near(p)[1]
            t = np.array((.10 * math.sin(a), 0, -1.0))
            t = H.unit(t - n * (t @ n))
            s = np.cross(t, n)
            o = p - t * .30
            rim = [(-.55, -.02), (.55, -.02), (.95, .26), (.86, .52), (0, .94), (-.86, .52), (-.95, .26)]
            pts = [o + s * u * wide * .60 + t * v * .70 + n * (.03 + .13 * v + e) for u, v in rim for e in (-.05, .03)] + [o + t * .10 + n * .15, o + t * .68 + n * .23]
            b.solid("Body", [hull(pts)], lambda c, q, z=z: mix(gold(c, q), PALE, .5 * (z - 2.7) / 2.1))

    # ---- legs: feathered thighs like trousers, armoured shanks, talons that could lift a horse
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .14)):
        hip = np.array((.60 * s, .30, 2.75))
        knee, heel, foot = hip + (.34 * s, -.40 + dy, -.92), hip + (.36 * s, .16 + dy, -1.62), hip + (.42 * s, -.24 + dy, -2.75)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .3), hip, hip * .5 + knee * .5, knee, knee * .55 + heel * .45], [(.42, .50), (.60, .76), (.58, .70), (.50, .56), (.30, .32)], 8, (0, -1, 0))], 110, .05, 1).paint(plume)
        b.put("Leg" + tag, thigh)
        b.put("Leg" + tag, H.fur(thigh, [[knee + (.5 * s, .28, .16), knee + (.46 * s, -.36, .12), knee + (.0, -.62, .10), knee + (-.40 * s, -.40, .12)], [knee * .55 + hip * .45 + (.55 * s, .32, 0), knee * .55 + hip * .45 + (.52 * s, -.40, 0), knee * .55 + hip * .45 + (-.1 * s, -.66, 0)], [hip + (.5 * s, .34, -.12), hip + (.5 * s, -.36, -.16), hip + (.05 * s, -.62, -.20)]], (0, -.15, -1), .60, 6, COVER, "covert", 5), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.05, r=.25, h=.38)
        b.solid("Leg" + tag, [loft([knee * .8 + heel * .2, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.30, .28, .23, .28], 7, (0, -1, 0)), *toes], gold)
        for q in (.18, .46, .74):                           # plates down the shank
            p = heel * (1 - q) + foot * q
            b.solid("Leg" + tag, [hull([p + (x * .20, y, z) for x, y, z in ((-1, -.12, .16), (1, -.12, .16), (-.7, -.30, .12), (.7, -.30, .12), (-1.1, -.10, -.10), (1.1, -.10, -.10), (0, -.38, -.22))])], lambda c, n: mix(AMBER, GOLD, .5 + .5 * n[:, 2]))
        # an iron shackle on each leg; on one of them hangs what is left of the chain
        o = heel * .56 + foot * .44
        b.solid("Leg" + tag, [band(o, foot - heel, .34, .22, .07, 8)], (92, 98, 128))
        if s > 0:
            b.put("Leg" + tag, G.chain([o + (.30, .06, 0), o + (.62, .30, -.30), o + (.72, .72, -.52), o + (.60, 1.10, -.56)], .30, G.IRON), studs=False)
        b.solid("Leg" + tag, claws + [horn([heel + (0, .14, 0), heel + (0, .44, .06), heel + (0, .60, .30)], .13, 4, 3, up=(1, 0, 0), full=.4)], IRON)

    # ---- head: brow like a helmet, a beak like an axe
    f = _face.Face(b, (0, -.82, 5.55), 1.22, LIGHT, 4, "Body", (0, -.36, -.16), 22)
    h = f.h
    skull = hull([(.32, .56, .44), (.40, -.34, .52), (.56, .05, .14), (.54, -.44, .02), (.42, .48, -.36), (.38, -.50, -.30), (.22, .74, .12)], True)
    head = f.skull([skull], 150, plume, MOUTH)
    f.eyes(head, (.44, -.44, .16), (-.62, .76, -.14), [(-.40, -.13), (-.26, .13), (.34, .28), (.50, .08), (.08, -.25)], [(-.26, -.07), (-.15, .06), (.24, .18), (.28, .04), (.03, -.12)], IRON, RUST)
    b.put("Head", head)
    brow = hull([(.05, -.62, .42), (.10, -.98, .32), (.52, -.56, .52), (.96, .42, .96), (.62, -.28, .36), (.10, -.86, .22), (.24, -.08, .60), (.50, .30, .74)])
    b.solid("Head", h(*both(brow)), gold)
    b.solid("Head", h(*both(hull([(.42, -.42, -.10), (.62, -.10, .0), (.80, .36, -.16), (.58, .10, -.34), (.40, -.36, -.34), (.50, -.1, -.4)]))), gold)      # cheek plates
    beak = hull([(.24, -.42, .26), (.10, -.62, .38), (.28, -.44, -.12), (.13, -1.18, .28), (.21, -1.10, -.06), (.05, -1.40, .12), (.08, -1.42, -.12)], True)
    hook = horn([(0, -1.20, .10), (0, -1.50, .0), (0, -1.58, -.34), (0, -1.44, -.62)], .18, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", h(beak, hook, *both(hull([(.20, -.74, -.08), (.25, -.98, -.08), (.22, -.86, -.26)]))), lambda c, n: np.where((c[:, 1] < f.at((0, -1.24, 0))[1])[:, None], np.array(IRON, float), gold(c, n)))
    b.solid("Head", h(*both(hull([(.15, -.84, .24), (.21, -.80, .18), (.17, -.98, .18), (.20, -.96, .12), (.10, -.9, .17)]))), IRON)
    f.jaw([hull([(.30, -.34, -.14), (.26, -.40, -.38), (.16, -1.06, -.16), (.06, -1.24, -.14), (.10, -.98, -.36)], True)], 60, gold, MOUTH)
    b.solid("Jaw", f.j(hull([(.10, -.42, -.12), (.10, -.86, -.12), (0, -1.02, -.12), (0, -.7, -.05), (.06, -.45, -.06)], True)), (240, 100, 100))
    crest = [H.feather(f.at((x, .18 + .10 * abs(x), .50 - .3 * abs(x))), (x * .9, 1.0, .62 - .5 * abs(x)), long, .26, FLIGHT, (0, -.5, 1), .10) for x, long in ((0, 2.0), (.26, 1.75), (-.26, 1.75), (.46, 1.35), (-.46, 1.35))]
    b.put("Head", *crest, studs=False)
    neck = H.fur(whole, [[(.80, -.50, 4.72), (.70, .20, 4.80), (0, .42, 4.90)]], (0, .25, -1), .85, 3, COVER, "tuft", 7, both=True)       # a collar behind the breastplate
    b.put("Body", neck, studs=False)
    b.put("Body", H.fur(whole, [[(.62, .90, 2.90), (0, 1.02, 2.92), (-.62, .90, 2.90)], [(.86, .62, 3.42), (0, .82, 3.50), (-.86, .62, 3.42)], [(.80, .50, 4.02), (0, .62, 4.12), (-.80, .50, 4.02)]], (0, .5, -1), .92, 5, [(0, DEEP), (.5, RUST), (1, (246, 124, 34))], "covert", 9), studs=False)

    # ---- wings and tail
    w = H.wing((.66, .02, 4.45), 4.7, FLIGHT, COVER, fold=.30, lift=44, pitch=62, sweep_=8, size=1, under=[(0, (190, 48, 24)), (.6, (248, 128, 30)), (1, GOLD)])
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (.72 * s, 0, 4.45))
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
        # the outermost blades have come loose: gold with a molten core, they float before the wing's edge
        b.part("Blades" + tag, "Wing" + tag, "part", "float", np.array(w["tip"]) * (s, 1, 1))
        b.part("Blades" + tag + "Glow", "Blades" + tag, "glow", glow=LIGHT)
        out, wrist = np.array(w["tip"]) - w["wrist"], np.array(w["wrist"])
        n = H.unit(np.cross(out, np.array(w["elbow"]) - wrist))
        n = n if n[1] < 0 else -n
        for i, (turn_, far, big) in enumerate(((-4, 1.04, 1.05), (-19, 1.04, .92), (-34, 1.03, .80))):
            q = math.radians(turn_)
            d = H.unit(out * math.cos(q) + np.cross(n, out) * math.sin(q))
            side, o = np.cross(d, n), wrist + d * np.linalg.norm(out) * far
            for name, k, e in (("Blades" + tag, 1.0, .07), ("Blades" + tag + "Glow", .42, .11)):
                shape = hull([o + d * u * big + side * v * k * big + n * e_ for u, v, e_ in ((.0 + .22 * (1 - k), 0, 0), (.30, -.20, 0), (.30, .20, 0), (.95 - .3 * (1 - k), -.12, 0), (.95 - .3 * (1 - k), .16, 0), (1.42 - .5 * (1 - k), .08, 0), (.42, 0, e), (.42, 0, -e))])
                b.solid(name, [shape if s > 0 else flip(shape)], gold)
        b.spot("Tip" + tag, np.array(w["tip"]) * (s, 1, 1), "Wing" + tag)
    b.part("Tail", "Body", "part", "fan", (0, 1.15, 2.50))
    b.put("Tail", H.fan((0, 1.10, 2.55), (0, 1, -.80), 3.3, 7, FLIGHT, 84, cover=COVER, bend=.14), studs=False)

    b.spot("Chest", (0, -1.3, 3.9), "Body")
    b.spot("Tail", (0, 2.6, 1.4), "Tail")
    return b
