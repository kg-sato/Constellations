"""After-fall storyboards v4 (owner, 2026-12-21): the fall in under 6 s with a villain a child reads at once, and a pet reveal
that ramps up slowly -> review canvas cards v4-01..03 in qa/canvas/10-motion-storyboards/.

Reuses the engine of tools/storyboard_v3.py (page, player, sliders, node smoke run) and adds the storm monster, light leaks,
the white silhouette and the tension curve.   python tools/storyboard_v4.py [--no-smoke]"""
import html
import json
import sys

import storyboard_cards as v1
import storyboard_v2 as v2
import storyboard_v3 as v3
from storyboard_v2 import E, beat, pet, snd

OUT, STATUS, swap = v1.OUT, "PLAN v4", v2.swap
v1.STATUS[STATUS] = "remade"
v1.TYPES |= {"boss", "leak", "psil", "tens"}
v1.NEEDS.update({"boss": v1.XY, "leak": v1.XY, "psil": v1.XY, "tens": ("v",)})
hk, sc, bars, site = v3.hk, v3.sc, v3.bars, v3.site
GREY, GREEN, BLUE, PURPLE, GOLD = "#e8edf5", "#5cff7a", "#409cff", "#b45cff", "#ffc428"

JS = r"""
// ---- v4 (2026-12-21): the storm monster, light leaking out of a cloud, the white silhouette, the tension curve ----
GUIDE.tens = 1;
const BODY4 = [[-0.95, 0.1, 0.5], [-0.62, -0.32, 0.52], [-0.18, -0.55, 0.56], [0.32, -0.52, 0.55], [0.7, -0.25, 0.52], [0.98, 0.14, 0.48], [-0.5, 0.42, 0.55], [0.05, 0.5, 0.6], [0.58, 0.44, 0.54], [0, 0, 0.8]];
// x, y = its middle; s = its width / 2.6; eyes 0..1 open; mouth 0..1; fists 0..1 up; dark 0..1 = only the eyes show
R.boss = (ctx, o, t) => {
  const S = (o.s || 0.4) * H, eyes = clamp(o.eyes == null ? 1 : o.eyes), m = clamp(o.mouth || 0), dk = clamp(o.dark || 0), lw = Math.max(1, S * 0.035);
  ctx.translate(o.x * W + Math.sin(t * 40) * (o.shake || 0) * S * 0.03, o.y * H + Math.sin(t * 1.8) * S * 0.03); ctx.rotate((o.rot || 0) * PI / 180); ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  const puffs = (grow, dy, col, k) => { ctx.fillStyle = col; for (const [x, y, r] of BODY4) { ell(ctx, x * S, y * S + dy, r * S * k + grow, r * S * 0.86 * k + grow); ctx.fill(); } };
  const fists = clamp(o.fists || 0);
  for (const s of [-1, 1]) { // two cloud fists on a wisp of an arm
    const fx = s * S * (1.45 + 0.1 * fists), fy = S * (0.55 - 1.15 * fists) + (s > 0 ? (o.swat || 0) * S * 1.5 : 0);
    ctx.strokeStyle = '#1a0a3c'; ctx.lineWidth = S * 0.34; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(s * S * 0.9, S * 0.2); ctx.quadraticCurveTo(s * S * 1.35, S * 0.45, fx, fy); ctx.stroke();
    for (const [c, g] of [['#1a0a3c', lw * 1.6], [mixHex('#4a2a8e', '#1a0a3c', dk), 0]]) { ctx.fillStyle = c; for (const [a, b] of [[-0.18, 0], [0.18, 0.02], [0, -0.18], [0, 0.16]]) { ell(ctx, fx + a * S, fy + b * S, S * 0.25 + g, S * 0.23 + g); ctx.fill(); } }
  }
  puffs(lw * 2, S * 0.03, '#150830', 1);
  puffs(0, 0, mixHex('#3a1f7a', '#1a0a3c', dk), 1);
  ctx.save(); ctx.globalAlpha *= 1 - dk; puffs(-S * 0.06, -S * 0.09, '#5a35ad', 0.86); ctx.restore();
  for (const s of [-1, 1]) { ctx.save(); ctx.translate(s * S * 0.58, -S * 0.92); ctx.scale(s, 1); ctx.beginPath(); // lightning horns
    [[0, 0.22], [0.12, -0.2], [0.3, -0.12], [0.36, -0.62], [0.52, -0.02], [0.34, -0.02], [0.3, 0.26]].forEach(([x, y]) => ctx.lineTo(x * S, y * S)); ctx.closePath();
    ctx.shadowColor = '#ffe14a'; ctx.shadowBlur = 12; ctx.globalAlpha *= 1 - dk * 0.6; ctx.fillStyle = '#ffd21f'; ctx.fill(); ctx.shadowBlur = 0; ctx.strokeStyle = '#150830'; ctx.lineWidth = lw; ctx.stroke(); ctx.restore(); }
  if (eyes > 0.02) for (const s of [-1, 1]) { ctx.save(); ctx.translate(s * S * 0.42, -S * 0.2); ctx.scale(s, eyes); ctx.beginPath(); // angry eyes: high outside, low inside
    ctx.moveTo(-S * 0.3, S * 0.1); ctx.lineTo(S * 0.34, -S * 0.26); ctx.quadraticCurveTo(S * 0.38, S * 0.2, S * 0.02, S * 0.2); ctx.closePath();
    ctx.shadowColor = '#ff3b30'; ctx.shadowBlur = 16; ctx.fillStyle = '#ffdf3b'; ctx.fill(); ctx.shadowBlur = 0; ctx.strokeStyle = '#150830'; ctx.lineWidth = lw * 1.2; ctx.stroke();
    ctx.fillStyle = '#e01e1e'; ell(ctx, S * 0.06 - s * (o.look || 0) * S * 0.08, S * 0.04, S * 0.075, S * 0.11); ctx.fill(); ctx.restore(); }
  if (m > 0.02) {
    const w = S * 0.72, h = S * 0.66 * m, y0 = S * 0.16; ctx.beginPath(); ctx.moveTo(-w, y0 - S * 0.06); ctx.quadraticCurveTo(0, y0 + S * 0.08, w, y0 - S * 0.06); ctx.quadraticCurveTo(w * 0.9, y0 + h * 1.25, 0, y0 + h * 1.3); ctx.quadraticCurveTo(-w * 0.9, y0 + h * 1.25, -w, y0 - S * 0.06); ctx.closePath();
    ctx.save(); const g = ctx.createRadialGradient(0, y0 + h * 0.6, 2, 0, y0 + h * 0.6, w); g.addColorStop(0, o.glow || '#6d1fd0'); g.addColorStop(1, '#12042c'); ctx.fillStyle = g; ctx.fill(); ctx.clip();
    ctx.fillStyle = '#ffffff'; for (let i = 0; i < 7; i++) { const x = -w + (i + 0.5) * w * 2 / 7, d = Math.min(h * 0.42, S * 0.2); ctx.beginPath(); ctx.moveTo(x - w / 7, y0 - S * 0.08); ctx.lineTo(x, y0 + d); ctx.lineTo(x + w / 7, y0 - S * 0.08); ctx.fill(); if (i % 2) { ctx.beginPath(); ctx.moveTo(x - w / 8, y0 + h * 1.35); ctx.lineTo(x, y0 + h * 1.3 - d); ctx.lineTo(x + w / 8, y0 + h * 1.35); ctx.fill(); } }
    ctx.restore(); ctx.strokeStyle = '#150830'; ctx.lineWidth = lw * 1.4; ctx.stroke();
  } else if (dk < 0.5) { ctx.strokeStyle = '#150830'; ctx.lineWidth = lw * 1.8; ctx.beginPath(); for (let i = 0; i <= 6; i++) ctx.lineTo((-0.42 + i * 0.14) * S, S * (0.3 + (i % 2) * 0.09)); ctx.stroke(); }
};
// n beams of light leaking out of (x, y) in colour c
R.leak = (ctx, o, t) => {
  const r = (o.r || 0.5) * H, n = Math.round(o.n || 3); ctx.translate(o.x * W, o.y * H); ctx.globalAlpha = o.al == null ? 0.8 : clamp(o.al); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) { const a = rnd(i * 7 + 3) * PI * 2 + Math.sin(t * 0.7 + i) * 0.1, w = 0.05 + rnd(i + 11) * 0.09, g = ctx.createRadialGradient(0, 0, r * 0.05, 0, 0, r); g.addColorStop(0, hexA(o.c || '#ffffff', 0.95)); g.addColorStop(1, hexA(o.c || '#ffffff', 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r * (0.75 + 0.25 * Math.sin(t * 9 + i * 2)), a - w, a + w); ctx.closePath(); ctx.fill(); }
};
R.psil = (ctx, o, t) => { ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); petSil(ctx, o.sp, o.x * W, o.y * H, (o.s || 0.3) * H, o.c || '#ffffff', t * (o.still ? 0 : 1)); };
// guide: how tense each beat should feel, v = [beat levels], i = this beat
R.tens = (ctx, o) => {
  const w = W * 0.3, h = H * 0.13, x0 = W * 0.02, y0 = H * 0.98, n = o.v.length; rr(ctx, x0, y0 - h, w, h, 3); ctx.fillStyle = 'rgba(10,12,18,.8)'; ctx.fill();
  const X = (i) => x0 + 4 + (w - 8) * i / (n - 1), Y = (v) => y0 - 3 - (h - 9) * v; ctx.beginPath(); o.v.forEach((v, i) => ctx.lineTo(X(i), Y(v))); ctx.strokeStyle = '#ff5fa2'; ctx.lineWidth = 1.4; ctx.stroke();
  const i = Math.min(n - 1, o.i + o.k), a = Math.floor(i), b = Math.min(n - 1, a + 1); ctx.fillStyle = '#ffffff'; ell(ctx, X(i), Y(o.v[a] + (o.v[b] - o.v[a]) * (i - a)), 2.6, 2.6); ctx.fill(); ctx.font = '800 5px ' + FONT; ctx.textAlign = 'left'; ctx.fillText('SUSPENSE', x0 + 4, y0 - h + 7);
};
"""

# ---- 1. the fall ----


def fly(dark, **kw):
    return E("zbg", isl=False, clouds=3, cs=30, dark=dark, **kw)


def three(y=.55, **kw):
    return [pet(.62, y, .1, "chick", air=True, fly=True, flip=True, **kw), pet(.74, y + .1, .1, "robin", air=True, fly=True, flip=True, **kw),
            pet(.85, y + .02, .09, "piglet", air=True, flip=True, **kw)]


CLOUDS = [(.5, .82, .26, "chick", 0.0), (.69, .84, .28, "robin", .22), (.88, .9, .28, "piglet", .44)]
FALL = dict(
    id="v4-fall", file="v4-01-fall-storm-monster.html", name="1. The fall: the storm monster steals the pets",
    trigger="Stamina hits 0 in flight. First landing plays all of it; every later landing starts at 'Swat' (2.4 s to the pick).",
    code="After your OK: src/client/Pets/WakeReveal.luau (phases), StormClouds.luau (the monster replaces Aeolus), CameraController.luau",
    verdict="One idea per shot and nothing to read: a monster made of storm steals pets, hits you, you fall, you pick one. The old man (Aeolus) is gone. Clouds can be tapped from the moment they land.",
    now="12.5 s of scene before the player can pick (measured in Play: pick at 12.53 s), 14 beats, an old bearded man as the villain, and a line of text on every beat.",
    plan="6.0 s to the pick in 7 beats, no text until 'Pick a pet!'. The villain is a huge storm cloud with burning eyes, lightning horns and teeth: it is seen first as a shadow, then as eyes, then whole.",
    beats=[
        beat("Shadow", .7, "Behind the player, the flight camera", "Fov 70", "Flies with three wild pets; the wings sputter", "The three pets flap beside you",
             "The HUD slides away; no text", "The light goes dark as a huge shadow passes over", "The music cuts out; one low rumble",
             [fly(0, to={"dark": .55}), hk(.32, .66, .5, [[0, "flight"], [.6, "sputter"]], back=True, wst="open", flap=True, air=True), *three(),
              bars(0, to={"h": .09}, a=.5, b=1), snd("rumble (low)", .2)]),
        beat("Eyes", .8, "Cut in front of the player, looking past them into the dark cloud", "Fov 50, slow push in", "Brakes in the air, wings wide, looks up", "The pets hide behind the player",
             "none", "Two burning eyes open in the dark cloud", "Silence, then one deep thump as the eyes open",
             [fly(.75), E("boss", x=.56, y=.4, s=.34, dark=1, eyes=0, kf={"eyes": [[0, 0], [.4, 0], [.55, 1]], "s": [[0, .32], [1, .37]]}),
              hk(.2, .95, .42, [[0, "flight"], [.4, "recoil"]], back=True, wst="open", air=True), snd("THUMP", .45), bars()]),
        beat("ROAR", .9, "Low angle: it fills the frame and looks down at you", "Fov 60, hard shake", "Thrown back, an arm over the face", "The pets scream",
             "none", "Lightning lights the whole monster; wind lines blast past the camera", "Thunder + a monster roar, the loudest sound of the scene",
             [fly(.6), E("flash", c="#fff6c8", al=.8, a=0, b=.2, on=[0, .2]), E("rays", x=.55, y=.45, r=.9, c="#8a5cff", al=.5),
              E("boss", x=.55, y=.46, s=.42, dark=0, fists=0, mouth=.1, shake=1, kf={"mouth": [[0, .1], [.15, 1], [1, .95]], "s": [[0, .36], [.15, .5], [1, .54]], "fists": [[0, 0], [.2, 1]]}),
              hk(.14, .98, .34, [[0, "recoil"], [.2, "gustHit"]], back=True, wst="open", air=True), E("shake", amp=6), bars(), snd("ROAR", .05)]),
        beat("It eats the pets", 1.1, "Side view: the player left, the mouth right", "Fov 55", "Reaches for the last pet and misses by a hand", "One, two, three: sucked into the mouth",
             "none", "The mouth glows grey, purple, gold as each pet goes in", "Three gulps, each lower",
             [fly(.6), E("boss", x=.78, y=.45, s=.42, mouth=.9, fists=.3, kf={"mouth": [[0, .9], [.84, .9], [.9, 0]]}),
              E("swirl", x=.76, y=.62, r=.3, n=5),
              pet(.4, .5, .11, "chick", air=True, fly=True, kf={"x": [[0, .4], [.3, .77]], "y": [[0, .5], [.3, .62]], "s": [[0, .11], [.22, .09], [.3, .01]]}, on=[0, .3]),
              pet(.45, .7, .11, "robin", air=True, fly=True, kf={"x": [[0, .45], [.3, .5], [.56, .77]], "y": [[0, .7], [.56, .62]], "s": [[0, .11], [.48, .09], [.56, .01]]}, on=[0, .56]),
              pet(.36, .62, .11, "piglet", air=True, kf={"x": [[0, .36], [.5, .42], [.84, .77]], "y": [[0, .62], [.84, .62]], "s": [[0, .11], [.74, .09], [.84, .01]]}, on=[0, .84]),
              hk(.2, .72, .44, [[0, "flight", "shock"], [.6, "reachOut", "yell"]], look=1, wst="open", flap=True, air=True), bars(), snd("GULP ×3", .28)]),
        beat("Swat", .6, "Same side; the camera is hit too", "Fov 55, 0.06 s freeze on the hit", "Swatted out of the sky", "It swings one cloud fist",
             "none", "White hit frame, feathers fly", "A huge soft WHACK",
             [fly(.6), E("boss", x=.74, y=.42, s=.42, fists=1, kf={"rot": [[0, -8], [.35, 14], [1, 6]], "fists": [[0, 1], [.35, .1], [1, .2]]}),
              hk(.3, .62, .44, [[0, "recoil", "shock"], [.36, "gustHit", "ouch"], [1, "tumble", "ouch"]], look=1, air=True, kf={"x": [[0, .3], [.36, .3], [1, -.1]], "y": [[0, .62], [.36, .62], [1, 1.05]]}),
              E("flash", c="#ffffff", al=.9, a=.34, b=.5, on=[.34, .5]), E("bits", kind="feather", dir="out", x=.3, y=.55, r=.4, n=12, sz=.04, a=.36, b=1, on=[.36, 1]),
              E("shake", amp=7, on=[.34, 1]), bars(), snd("WHACK", .35)]),
        beat("Fall and crash", .9, "Follows the player down, stops dead on the ground", "Fov 75 to 60", "Tumbles, then face-plants and bounces once", "High above, the monster laughs so hard that three clouds drop out of its mouth",
             "none", "Speed lines, then a dust ring", "Falling wind, monster laugh, THUD",
             [E("zbg", sea=.5, dark=.35), E("streaks", dir="up", n=22, al=.5, sp=5, on=[0, .55]), E("boss", x=.72, y=.2, s=.2, mouth=.7, shake=.6),
              E("site", gy=.72, cols=[[.08, .5, 1], [.93, .44, 0]], on=[.35, 1]),
              hk(.3, .3, .4, [[0, "tumble", "ouch"], [.55, "crashSprawl", "ouch"]], kf={"y": [[0, .2], [.55, .95], [.68, .88], [.8, .95]]}),
              E("dust", x=.3, y=.95, r=.2, c="#ffffff", a=.55, b=1, on=[.55, 1]), E("shake", amp=6, a=.55, on=[.55, 1]), bars(), snd("THUD", .55)]),
        beat("Clouds land", 1.0, "The pick's camera already: over the player's shoulder", "Fov 50", "Lifts the head at each thud, jumps up at the third", "Boom, boom, boom: three storm clouds, a pet's shape kicking inside each",
             "Clouds can be tapped from their thud on", "A dust ring and the cloud's own lightning colour on each thud", "Three thuds, each louder",
             [*site(dark=.25), *[sc(x, y, s, sp, g=.6, kf={"y": [[0, -.3], [.12 + a, y], [.2 + a, y - .06], [.28 + a, y]]}, a=0) for x, y, s, sp, a in CLOUDS],
              *[E("dust", x=x, y=y, r=.16, c="#ffffff", a=.12 + a, b=min(1, .5 + a), on=[.12 + a, 1]) for x, y, s, sp, a in CLOUDS],
              hk(.17, .97, .6, [[0, "crashSprawl", "ouch"], [.6, "kneel", "wide"], [1, "stand", "grit"]], look=1), E("shake", amp=3), bars(.09, to={"h": 0}), snd("BOOM ×3", .12)]),
        beat("Pick", 2.0, "Holds still", "Fov 50", "Looks at the cloud under the cursor", "The pets kick inside the clouds; the monster flies off small in the back",
             "'Pick a pet!' (Tap Simulator title look). The only words of the scene, because it is the only thing to do", "The cloud under the cursor lights up", "Soft wind; a cry from the hovered cloud",
             [*site(dark=.1), E("boss", x=.86, y=.16, s=.06, to={"x": 1.1}), *[sc(x, y, s, sp, g=.35, kf={"g": [[0, .3], [.4, .3], [.5, 1 if sp == "robin" else .3]]}, hl=1 if sp == "robin" else 0) for x, y, s, sp, a in CLOUDS],
              hk(.17, .97, .6, [[0, "stand", "grit"], [.5, "point", "grit"]], look=1),
              E("tsr", v="Pick a Pet!", x=.62, y=.2, s=.12, c="sky", glow="#8fe9ff", sc=.3, to={"sc": 1}, b=.12, e="back"),
              E("cursor", x=.9, y=.5, to={"x": .69, "y": .72}, b=.45, e="io")]),
    ])


# ---- 2 and 3. the reveal ----
X, Y = .56, .9


def knocks(colors, tens, sp, dur=.75):
    """One beat per knock: the cloud jumps, a new crack leaks light, and the light climbs one rarity."""
    out = []
    for i, (name, c) in enumerate(colors):
        k = (i + 1) / len(colors)
        out.append(beat(
            f"Knock {i + 1}: {name}", round(dur + .1 * i, 2), "Closer with every knock", f"Fov {46 - 4 * i}", ["Flinches", "Steps back", "Hands up to the face", "Leans in, cannot look away", "Holds the breath"][min(i, 4)],
            "The pet kicks once from the inside", "none: the colour says how rare it is getting",
            f"The cloud jumps, one more crack of light; the light turns {name.lower()}", f"One heartbeat, then a knock, one note higher than the last ({i + 1})",
            [*site(dark=.55 + .08 * min(i, 4)), E("dim", c="#05020f", al=.25 + .1 * min(i, 4)), E("leak", x=X, y=Y - .22, r=.35 + .12 * i, n=2 + 2 * i, c=c, al=0, kf={"al": [[0, 0], [.28, 0], [.34, .9], [1, .6]]}),
             sc(X, Y, .36 + .035 * i, sp, c=c, sil=0, shake=.2 + .3 * i, kf={"dent": [[0, 0], [.26, .5], [.34, -.0], [.42, .3], [.55, 0]], "g": [[0, .2], [.28, .2], [.34, 1], [1, .55 + .1 * min(i, 4)]]}),
             hk(.2 - .015 * i, .97, .62, [[0, "stand", "grit"], [.34, ["stand", "recoil", "gasp", "peer", "gasp"][min(i, 4)], ["wide", "shock", "wide", "awe", "awe"][min(i, 4)]]], look=1),
             E("vignette", c="#000000", al=.3, kf={"al": [[0, .25], [.12, .6], [.3, .3], [.42, .6], [.6, .35]]}), E("shake", amp=1.5 + 1.2 * i, a=.3, b=.6, on=[.3, .6]),
             E("tens", v=tens, i=i + 1), bars(.09 + .008 * i), snd("heartbeat + KNOCK", .28)]))
    return out


def reveal(rid, file, title, colors, sp, pname, rarity, odds, pal, hold, extra=""):
    c, n = colors[-1][1], len(colors)
    tens = [.05] + [.12 + .5 * (i + 1) / n * (.6 + .4 * i / max(1, n - 1)) for i in range(n)] + [.85, 1, .45, .3, .2, .15]
    beats = [
        beat("Hush", .8, "Slow push toward the picked cloud", "Fov 50", "Puts a hand on the cloud, then leans back", "The other two clouds blow away behind",
             "none", "The world goes dark; only this cloud keeps its light", "The music fades to nothing; one heartbeat",
             [*site(dark=.3), E("dim", c="#05020f", al=0, to={"al": .3}), sc(X, Y, .34, sp, c=GREY, g=.2, sil=0),
              hk(.2, .97, .62, [[0, "push", "grit"], [.6, "stand", "wide"]], look=1), E("tens", v=tens, i=0), bars(.05, to={"h": .09}), snd("heartbeat", .5)]),
        *knocks(colors, tens, sp),
        beat("It shakes apart", 1.2 if n < 3 else 1.7, "Creeps in until the cloud fills the frame", "Fov 34", "Shields the eyes, peeks between the fingers", "The pet's black shape shows for the first time, only its outline",
             "none", "Light pours out of every crack; the shaking gets faster and faster", "Heartbeats run together into a drum roll that climbs",
             [*site(dark=.9), E("dim", c="#05020f", al=.6), E("leak", x=X, y=.5, r=.7, n=14, c=c, al=.5, to={"al": 1}),
              sc(X, .98, .6, sp, c=c, g=1, sil=0, shake=1, to={"shake": 3.4, "s": .7}, kf={"sil": [[0, 0], [.35, .2], [1, 1]]}),
              hk(.12, 1.02, .62, [[0, "gasp", "awe"], [.4, "shield", "squint"]], look=1), E("shake", amp=5), E("tens", v=tens, i=n + 1), bars(.12), snd("drum roll", 0)]),
        beat("FREEZE", hold, "Dead still", "Fov 34", "Frozen, mouth open", "Only the pet's shape, black on white",
             "none", "Everything stops: white frame, black silhouette", "Total silence",
             [E("dim", c="#ffffff", al=1), E("leak", x=.5, y=.5, r=.9, n=16, c=c, al=.35), E("psil", x=.5, y=.86, s=.52, sp=sp, c=c, still=True), E("tens", v=tens, i=n + 2)]),
        beat("There it is", .9, "Pulls back fast and circles the pet once", "Fov 50", "Jumps, both arms up", f"{pname} bursts out, lands, shakes and poses",
             "none yet: look at the pet first", f"Shockwave in {rarity.lower()} colour, rays, confetti", f"The {rarity.lower()} fanfare; the music comes back",
             [*site(dark=0), E("rays", x=X, y=.55, r=.9, c=c, al=.55), E("ring", x=X, y=Y, r=.08, to={"r": .7}, flat=True, fade=True, c=c), E("flash", c="#ffffff", al=.9, a=0, b=.25, on=[0, .25]),
              E("bits", kind="star", dir="out", x=X, y=.6, r=.6, n=22, sz=.03, c=c), pet(X, Y, .34, sp, hop=True, kf={"s": [[0, .1], [.25, .4], [.4, .34]]}),
              hk(.18, .97, .6, [[0, "gasp", "awe"], [.4, "cheer", "happy"]], look=1), E("tens", v=tens, i=n + 3), snd("fanfare", 0)]),
        beat("Name", .7, "Holds on the pet", "Fov 46", "Smiles at it", "Looks at the player", f"The name, then {rarity} under it", "none", "One slam",
             [*site(dark=0), E("rays", x=.42, y=.6, r=.8, c=c, al=.35), pet(.42, Y, .34, sp, hop=True), hk(.13, .97, .56, [[0, "stand", "happy"]], look=1),
              E("tsr", v=pname, x=.75, y=.42, s=.1, c="white", glow=c, sc=.3, to={"sc": 1}, b=.3, e="back"), E("tsr", v=rarity, x=.75, y=.55, s=.075, c=pal, glow=c, al=0, to={"al": 1}, a=.4, b=.6, on=[.4, 1]), E("tens", v=tens, i=n + 4), snd("SLAM", .1)]),
        beat("Odds", .8, "Same", "Fov 46", "Looks at the number, then the pet", "Hops", "1 in N counts up and slams", "Sparks on the slam", "Ticks, then a slam",
             [*site(dark=0), E("rays", x=.42, y=.6, r=.8, c=c, al=.35), pet(.42, Y, .34, sp, hop=True), hk(.13, .97, .56, [[0, "stand", "wide"]], look=1),
              E("tsr", v=pname, x=.75, y=.42, s=.1, c="white", glow=c), E("tsr", v=rarity, x=.75, y=.55, s=.075, c=pal, glow=c),
              E("tsr", cf=1, ct=odds, pre="1 in ", x=.75, y=.68, s=.08, c="white", glow="#ffffff", a=0, b=.6, kf={"sc": [[0, 1], [.6, 1], [.7, 1.4], [1, 1]]}), E("tens", v=tens, i=n + 5), snd("SLAM", .6)]),
        beat("Home", 1.0, "Lifts off with the player", "Fov 55 to 70", "Hugs the pet, leaps, wings open", "Rides in the player's arms", "none", "A white cloud wipe into the hub", "Whoosh",
             [*site(dark=0), hk(.42, .95, .6, [[0, "hug", "happy"], [.5, "hug", "happy"]], look=1, wst="open", flap=True, kf={"y": [[0, .95], [.45, .98], [1, -.1]]}),
              pet(.5, .78, .16, sp, air=True, kf={"y": [[0, .76], [.45, .79], [1, -.29]]}), E("flash", c="#ffffff", al=0, to={"al": 1}, a=.7, b=1), E("tens", v=tens, i=n + 6), snd("WHOOSH", .45)]),
    ]
    t = sum(b["d"] for b in beats[:n + 3])
    return dict(id=rid, file=file, name=title, trigger="The player taps a cloud.",
                code="After your OK: src/client/Pets/WakeReveal.luau (phases), StormClouds.luau (knock, leak), RevealStage.luau, RevealUI.luau",
                verdict=f"{t:.1f} s of build-up before you see the pet. The light climbs one rarity per knock, so every extra knock means it is getting better, and the player never knows if another is coming." + extra,
                now="3.1 s from the tap to the pet with no build-up (measured in Play: tap 19.32 s, pet free 22.90 s), the pet's shape visible in the cloud from the start, then 10.6 s of facts, wind and flying home.",
                plan="Hush, knocks that climb in colour and pitch, shaking that speeds up, a frozen white frame with only the shape, then the pet. Name, rarity and odds one at a time after it. Back home 3.4 s after the pet appears.",
                beats=beats)


COMMON = reveal("v4-reveal-common", "v4-02-reveal-common.html", "2. The reveal, Common: one knock", [("Grey", GREY)], "chick", "Sky Chick", "Common", 5, "white", .35)
LEGEND = reveal("v4-reveal-legendary", "v4-03-reveal-legendary.html", "3. The reveal, Legendary: five knocks",
                [("Grey", GREY), ("Green", GREEN), ("Blue", BLUE), ("Purple", PURPLE), ("Gold", GOLD)], "piglet", "Balloon Piglet", "Legendary", 1000, "gold", .7,
                " Common 1 knock, Uncommon 2, Rare 3, Epic 4, Legendary 5; Mythic and Secret add a sixth where the light goes out completely first.")
BOARDS = [FALL, COMMON, LEGEND]


def build_page():
    page, js = v3.build_page()
    page = swap(page, "<h3>NEW VERSION (v3: STORM CLOUDS, 2026-12-20)</h3>", "<h3>NEW VERSION (v4, 2026-12-21)</h3>")
    page = swap(page, "<th>AEOLUS · CLOUDS · PETS</th>", "<th>MONSTER · CLOUDS · PETS</th>")
    return page, swap(js, "\nfunction inWin(el, k)", JS + "\nfunction inWin(el, k)")


def card(b, page, js):
    e, ctrl = html.escape, v1.controls(b)
    ctrl["guides"] = {"type": "toggle", "label": "Guides: sounds, suspense curve", "value": True}
    ctrl["zone"] = {"type": "select", "label": "Section", "options": v2.ZONE_NAMES, "value": v2.ZONE_NAMES[0]}
    spec = {"id": b["id"], "name": b["name"], "bg": "sky", "zone": v2.ZONE_NAMES[0], "beats": b["beats"]}
    for key, val in {"NAME": e(b["name"]), "STATUS": STATUS, "CLS": "remade", "TRIGGER": e(b["trigger"]), "AREA": "After the fall, v4", "CODE": e(b["code"]),
                     "VERDICT": e(b["verdict"]), "NOW": e(b["now"]), "PLAN": e(b["plan"]), "NOWTITLE": "IN THE GAME NOW"}.items():
        page = page.replace("{{" + key + "}}", val)
    return "<!--CONTROLS\n" + json.dumps(ctrl, indent=1) + "\n-->\n" + page.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace("__JS__", js)


def main():
    page, js = build_page()
    for b in BOARDS:
        b["status"] = STATUS
        for x in b["beats"]:  # the curve draws over the letterbox bars
            x["draw"].sort(key=lambda el: el["t"] == "tens")
    errors = v1.check(BOARDS)
    if errors:
        sys.exit("\n".join(errors))
    paths = []
    for b in BOARDS:
        p = OUT / b["file"]
        p.write_text(card(b, page, js), encoding="utf-8")
        paths.append(p)
        print(p.name, " · ".join(f"{x['n']} {x['d']}" for x in b["beats"]), f"= {sum(x['d'] for x in b['beats']):.1f} s")
    if "--no-smoke" not in sys.argv and not v1.smoke(paths):
        sys.exit(1)


if __name__ == "__main__":
    main()
