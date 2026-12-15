"""chunk (Day 11): building blocks of the fat, cute pets, on top of petkit / sculpt.

The owner (2026-12-14): "The current models are too skinny for the pets. Can you increase the fatness of them as well as
make them look more cute? Look at how Steal an Egg makes their models." Measured on that game's pets (bear, dog, duckling,
raccoon, red panda, frog, tiger; frames in References/I_Steal_an_Egg):
  - head and body are rounded BLOCKS of nearly the same width, studded on every broad face, with a small bevel;
  - the head is 45 to 55 % of the height and sits right on the body: no neck, no waist;
  - legs are thick square posts (a third to 40 % of the body's width each), short (20 to 28 % of the height), flush with
    the sides, with a paler foot and two toe cuts;
  - eyes are big dark squares, far apart, low on the face, with one large white shine in the same corner of both;
  - the muzzle is a pale block with a dark nose on its top edge; ears, tail, horns and wings are short and thick;
  - two or three flat colours in big areas.
Our pets keep their small cubes, their colours, their species marks and their part names (the game animates those).

A species file in tools/art/pets11/ replaces the older builder of the same name in pets5/. Units are design units: make a
pet about 2.0 to 2.4 high and let petkit scale it. Front = -Y, up = +Z, +X = the pet's left.
"""
from petkit import *          # noqa: F401,F403
from petkit import SPEC, GROW, sculpt, face_on, s_box, s_ell, rich_ramp
import studlib as S

# The shine keeps a dark rim, so the eye stays one shape on a white pet. 5 x 6 cells at the default pitch: an eye is
# about a quarter of the head's width and a third of its height.
EYE = [".###.",
       "#WW##",
       "#WW##",
       "#####",
       "####w",
       ".###."]
EYE_BOX = ["#####",          # square (birds, robots, reptiles)
           "#WW##",
           "#WW##",
           "#####",
           "####w",
           "#####"]
EYE_SMALL = ["####",
             "#WW#",
             "####",
             "####"]
EYE_ANGRY = ["#....",        # a straight brow: the proud ones (wolves, dragons, griffin)
             "###..",
             "#WW##",
             "#WW##",
             "####w",
             ".###."]


def chunk_pet(pid, pitch=0.055, grow=None, **extra):
    """like petkit.new_pet, but built on the lattice it is written on (no PITCH_K). Keys P, S, A are the PetsConfig
    colours; eye, shine, nose, blush and mouth are there for every pet. grow = size factor on the blueprint size"""
    rar, size, _, P, Sc, A = SPEC[pid]
    pal = {"P": P, "S": Sc, "A": A, "eye": (26, 22, 34), "shine": (255, 255, 255), "w": (120, 116, 140), "nose": (44, 34, 42),
           "mouth": (70, 40, 52), "blush": (255, 150, 170)}
    pal.update(extra)
    pal = {k: (v if isinstance(v, list) else rich_ramp(v)) for k, v in pal.items()}
    p = S.Pet(pid, rar, size * (GROW.get(pid, 1.0) if grow is None else grow), pal)
    p.pitch0 = p.pitch = pitch
    p.stud = 4
    p.eye_grow = 1.0
    p.keep_covered = True                                                                    # sculpt.emit_all
    return p


def block(v, c, half, pal="P", rnd=0.2, stud=True, **kw):
    """a studded rounded block"""
    return v.box(c, half, pal, rnd=rnd, stud=stud, **kw)


def torso(p, c, half, pal="P", belly=None, rnd=0.24, motion="breathe", fat=1):
    """the Body part as one fat block. belly = a palette key for the chest and the underside; fat = how many cubes the
    belly bulges out on each side"""
    v = sculpt(p, p.part("Body", motion=motion), studs="ts")
    block(v, c, half, pal, rnd)
    w, l, h = half
    q = p.pitch
    if fat:                                                                                  # a bulging belly
        v.box((c[0], c[1], c[2] - 0.22 * h), (w + fat * q, l * 0.8, h * 0.66), pal, rnd=rnd * 0.9, stud=True)
    if belly:
        v.paint(s_box((c[0], c[1] - l, c[2] - 0.12 * h), (w * 0.62, l * 0.5, h * 0.74), rnd=0.08), belly)
        v.paint(s_box((c[0], c[1], c[2] - h), (w * 0.62, l * 0.8, h * 0.3), rnd=0.04), belly)
    return v


def post_leg(p, s, tag, x, y, top, r, pal="P", foot=None, knee=True, toes=True, ry=None, foot_h=None):
    """a thick square leg Leg<tag><L|R>, hinged on Body at height top (a cube or more
    inside the body block), standing on z = 0. knee=True adds the Shin part the
    four-legged walkers need. foot = a palette key for the paw (a little longer than the leg), toes = two toe cuts.
    Call inside `for s in p.sides()`. Returns the sculpt that carries the foot."""
    q = p.pitch
    ry = ry or r
    fh = foot_h or max(2 * q, 0.3 * top)
    # the hinge sits inside the body's block, so the hip needs no ball (petkit.leg1); the knee has one, a little smaller
    # than the leg, which fills the wedge that opens when the leg bends
    u = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=(x, y, top))
    u.ball = 0.01
    up = low = sculpt(p, u)
    if knee:
        kz = top * 0.5
        lo = p.part(u.name.replace("Leg", "Shin"), parent=u.name, motion="shin", pivot=(x, y, kz))
        lo.ball = 0.01
        up.box((x, y, (top + kz) / 2 + q), (r, ry, (top - kz) / 2 + q), pal, rnd=q)
        up.ell((x, y, kz), min(r, ry) - 1.2 * q, pal, keep=True)
        low = sculpt(p, lo)
        low.box((x, y, (kz + q) / 2), (r, ry, (kz + q) / 2), pal, rnd=q)
    else:
        low.box((x, y, top / 2 + q), (r, ry, top / 2 + q), pal, rnd=q)
    if foot:
        low.box((x, y - q, fh / 2), (r, ry + q, fh / 2), foot, rnd=q * 0.6)
    if toes:
        for dx in (-r * 0.36, r * 0.36):
            low.cut(s_box((x + dx, y - ry - 2 * q, fh * 0.3), (q * 0.5, 1.2 * q, fh * 0.3)))
    return low


def head(p, c, half, pal="P", rnd=0.24, pivot=None, cheeks=1):
    """the Head part as one fat block; cheeks = how many cubes the lower half bulges out on each side. Returns its sculpt"""
    H = p.part("Head", motion="nod", pivot=pivot or (0, c[1] + half[1] * 0.6, c[2] - half[2] * 0.7))
    h = sculpt(p, H, studs="ts")
    block(h, c, half, pal, rnd)
    if cheeks:
        h.box((c[0], c[1] - half[1] * 0.12, c[2] - 0.34 * half[2]), (half[0] + cheeks * p.pitch, half[1] * 0.7, half[2] * 0.48),
              pal, rnd=rnd * 0.8, stud=True)
    return h


def face(p, x, z, rows=EYE, blush=None, glow=None, pal=None, same=True, parent="Head"):
    """the pair of eyes, stamped on the front of the head (x = each eye's distance from the middle); blush = a palette
    key for a cheek mark under and outside each eye. Call it before muzzle(), a beak or a brow: a stamp lands on
    the first cell it meets from the front"""
    q = p.pitch
    face_on(p, parent, rows, x, z, pal=dict({"w": "w"}, **(pal or {})), same=same, glow=glow)
    if blush:
        drop = (len(rows) / 2 + 1.5) * q
        for s in (1, -1):
            sculpt(p, parent).stamp(["bbbb", "bbbb"], s * (x + 1.5 * q), z - drop, pal={"b": blush})


def muzzle(h, c, half, pal="S", nose="nose", mouth=True, rnd=0.07, nose_w=0.45):
    """a pale block on the front of the head with a dark nose on its top edge and a small w-shaped mouth"""
    q = h.s
    h.box(c, half, pal, rnd=rnd)
    front, top = c[1] - half[1], c[2] + half[2]
    if nose:
        h.box((c[0], front, top - 1.2 * q), (max(half[0] * nose_w, q), 1.1 * q, 1.2 * q), nose, rnd=q * 0.5)
    if mouth:
        h.stamp(["m..m..m", ".mm.mm."], c[0], c[2] - half[2] * 0.5, pal={"m": "mouth"})
