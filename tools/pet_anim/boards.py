"""Board specs for the pet animation storyboards (built by build.py into qa/canvas/15-pet-animations/).

Each board: file, name, scene (scenes/*.js), cfg (passed to the scene as CFG), header text, beats. A beat: k (key the
scene script uses), n (name), d (seconds), frame (camera/framing), joints (what moves, how far, how fast), vfx (where it
renders: UI = ScreenGui, 3D = inside the ViewportFrame, WORLD = workspace), sfx (AudioConfig keys), jl (joint callouts:
[actor, part, text, families]).
"""

TIER_NAME = {1: "T1 PALS", 2: "T2 SHOW-OFFS", 3: "T3 LEGENDS", 4: "T4 ASCENDED", 5: "T5 SECRET"}
TIER_CSS = {1: "#9be37b", 2: "#7d9bff", 3: "#ffb347", 4: "#ffe28c", 5: "#28ffe6"}


def beat(k, n, d, frame, joints, vfx, sfx, jl=None, note=None):
    b = dict(k=k, n=n, d=d, frame=frame, joints=joints, vfx=vfx, sfx=sfx)
    if jl:
        b["jl"] = jl
    if note:
        b["note"] = note
    return b


RIG_LIDS = ("Lids are the one rig change these boards need: LidL and LidR per pet (the eye's footprint from sculpt.face_on, "
            "in the head's skin colour, 0.02-0.03 studs proud of the eyes, hidden at rest). Blink = show them, scaled down from "
            "their top edge. Today HeadFace holds both eyes in one part cut out of the Head, so a blink cannot be faked without "
            "opening holes; all 132 sculpts get re-exported once.")
CODE_MENU = ("Today: ScreenKit.petPreview -> PetVisualController.CreateViewportPreview / attachPreview (camera orbits yaw += dt*0.5, "
             "the model is never posed), ScreenKit.popOut (outline = a static clone, shadow placed once from the feet), "
             "grid tiles = Kit.petPicture (render once). Plan: pose the card rig every frame with direct CFrames like "
             "Kit.flapWings, pose the outline copy with it, re-measure the shadow each frame.")
NOW_MENU = ("The side card spins the pet on a turntable and the pet itself never moves: no breath, no blink, no look, no reaction. "
            "The outline copy and the shadow are placed once, so nothing could move without them coming apart. Grid tiles are "
            "still pictures (that stays: they are cheap and the eye goes to the card).")
WHERE_MENU = "Pets menu: the stat card's ViewportFrame"
PET_CTL = lambda opts, label="Pet in the card": {"pet": {"type": "select", "label": label, "options": opts, "value": opts[0]}}

# ---------------------------------------------------------------------------------------------- menu idles, one per tier
MENU_T1 = dict(
    file="v1-02-menu-idle-t1-pals.html", name="Menu idle: T1 Pals (Common, Uncommon)", scene="menu.js", tier=1,
    cfg=dict(tier=1, pets=[["Prism Fox (Uncommon)", "fox", "Uncommon"], ["Sky Chick (Common)", "chick", "Common"], ["Cloud Slime (Common)", "slime", "Common"]],
             others=[["chick", "Common"], ["slime", "Common"], ["puppy", "Rare"], ["shark", "Epic"], ["lion", "Legendary"]]),
    controls=PET_CTL(["Prism Fox (Uncommon)", "Sky Chick (Common)", "Cloud Slime (Common)"]),
    where=WHERE_MENU, subject="Subject: Prism Fox; switch to Sky Chick or Cloud Slime with the Pet control",
    code=CODE_MENU,
    fix="Every joint is a spring with its own rate, so nothing moves on one shared sine. Blinks come every 2.2-5.5 s (one in "
        "five doubled). The eyes lead and the body follows, and the pet reacts to you instead of spinning on a turntable.",
    rig="Uses today's parts: Body, Head, EarL/R, Tail, LegFL..HR + ShinFL..HR, WingL/R for birds. " + RIG_LIDS,
    now=NOW_MENU,
    plan="The base life layer every pet gets: breath, blinks, saccades, weight shifts, springy ears and tail. On top of it: one "
         "idle per body family (fox scratches, chick preens, slime squishes), a notice when the card opens or the pet is "
         "selected, and a happy hop. Common: plain. Uncommon: green sparkles on the big moments.",
    index="Base life layer + one family idle, notice, happy hop; Uncommon sparkles",
    beats=[
        beat("breathe", "Breathing, settled", 1.8,
             "ViewportFrame camera fixed at 3/4 (yaw 28, pitch 9); the pet fills 41 % of the card height. No turntable.",
             ["Body: rises 2.2 % of its height on a 3.2 s breath; roll shifts weight 1.2-2.8 deg every 3-6.5 s.",
              "Head: +1.8 deg on the in-breath; saccades of up to 7 deg every 1.3-3.9 s (spring 3.2 Hz, damping 0.62: a small overshoot).",
              "Tail: raised 8 deg, sways 5 deg at 0.45 Hz. Ears ride the breath."],
             "UI: the shadow ellipse is re-measured from the feet every frame, so it breathes with the body.", "none",
             jl=[["pet", "Head", "Head: 7 deg saccades, 3.2 Hz spring"], ["pet", "Body", "Body: 2.2 % breath, 3.2 s"], ["pet", "Tail", "Tail: 5 deg at 0.45 Hz"]]),
        beat("blink", "Double blink", 0.6, "Fixed.",
             ["LidL/LidR: close 0.07 s, hold 0.04 s, open 0.12 s; the second blink starts 0.32 s later.",
              "EarL/R: flick back after the second blink (spring 4.2 Hz, damping 0.3)."],
             "none", "none",
             jl=[["pet", "LidL", "LidL/R: 0.07 s close, 0.12 s open"], ["pet", "EarL", "Ears flick after the blink", "four"]],
             note="Needs the LidL/LidR rig change."),
        beat("glance", "Glance off the card", 1.4,
             "Camera pans 10 px toward the look (the frame follows the eyes) and eases back in 0.3 s.",
             ["Head: turns toward a point off the card's left in 0.25 s (look spring x1.6), +6 deg up; holds 0.6 s; returns.",
              "Body: turns 22 % of the way, 0.15 s later (eyes lead, body follows). EarL/R: perk 0.6 toward the look."],
             "none", "none",
             jl=[["pet", "Head", "Head: ~35 deg in 0.25 s"], ["pet", "Body", "Body follows 22 %, 0.15 s late"]]),
        beat("idle", "Family idle (fox: ear scratch)", 2.6, "Fixed.",
             ["Four legs (fox): sits in 0.35 s; LegHL swings +70 deg and ShinHL -50 deg, scratches at 7 Hz (14 deg); Head rolls -20 deg and turns 28 deg into the paw; lids 60 % closed in bliss.",
              "Then a wet-dog shake: Body roll 11 deg at 8 Hz, decaying over 0.6 s; ears and tail lag through their springs.",
              "Bird (chick): head turns 72 deg to its own left wing, WingL lifts 34 deg, three nibbles (head pitch 9 deg at 6 Hz), a small shake.",
              "Round (slime): squashes to 0.66 with eyes shut, springs 0.9 studs up at 1.32 stretch, lands at 0.8 and jiggles."],
             ["UI: fur tufts in the body colour fly off on the shake (fox); one feather drifts down (chick); droplets and dust on landing (slime).",
              "Uncommon adds 5 green sparkles (UI) on the shake or the landing."],
             "Optional soft rustle on the shake (new: search 'fur shake' with tools/audio_search.py).",
             jl=[["pet", "LegHL", "LegHL +70 deg, 7 Hz scratch", "four"], ["pet", "Head", "Head roll -20, yaw +28", "four"], ["pet", "LidL", "Lids 60 %: bliss", "four"],
                 ["pet", "Head", "Head to the wing: 72 deg", "bird"], ["pet", "WingL", "WingL +34 deg", "bird"], ["pet", "Body", "Squash 0.66, stretch 1.32", "round"]]),
        beat("notice", "Notices you", 0.8,
             "Camera pushes in 7 % and lifts 0.25 studs: the frame leans in with the pet.",
             ["EarL/R: perk first (+0.28 rad forward, 0.1 s ahead of the head).",
              "Head: snaps to the lens (look spring x2.3), 4 deg up. Body: stretches to 1.05 and holds its breath (breath 20 %, no saccades): a beat of stillness. Tail stops."],
             "none: the stillness is the effect", "none",
             jl=[["pet", "EarL", "Ears first: +0.28 rad", "four"], ["pet", "Head", "Head to the lens, x2.3 speed"]]),
        beat("happy", "Happy hop", 1.0, "Camera stays pushed in 5 %.",
             ["Crouch 0.2 s (squash 0.82, ears back, tail down 12 deg), takeoff stretch 1.18, hop 0.6 studs: front legs tuck +32 / +60 deg, hind legs -34 deg.",
              "Land squash 0.82, then a 4.6 Hz jiggle. Tail wags 26 deg at 4.5 Hz. The head stays on the lens the whole time.",
              "Bird: wings flap 38 deg at 11 Hz in the air. Round: two hops, the second smaller."],
             ["UI: dust puff at the feet on landing; the shadow shrinks while airborne.", "Uncommon: 5 green sparkles (UI) at the top of the hop."],
             "PetGreet (0.35) on takeoff; BodyThud (0.2) on landing.",
             jl=[["pet", "LegFL", "Legs tuck in the air", "four"], ["pet", "Tail", "Tail: 26 deg at 4.5 Hz", "four"], ["pet", "Body", "Squash 0.82, stretch 1.18"]]),
        beat("rest", "Settles, slow blink", 2.4, "Camera eases back to rest over 0.4 s.",
             ["Head: tilts 8 deg and keeps soft eye contact (look spring x0.8).",
              "LidL/R: a slow blink (close 0.4 s, hold 0.3 s, open 0.4 s) with a 5 deg head dip; then the breathing loop resumes."],
             "none", "none",
             jl=[["pet", "Head", "Head tilt 8 deg"], ["pet", "LidL", "Slow blink: 0.4 / 0.3 / 0.4 s"]]),
    ])

MENU_T2 = dict(
    file="v1-02-menu-idle-t2-show-offs.html", name="Menu idle: T2 Show-offs (Rare, Epic)", scene="menu.js", tier=2,
    cfg=dict(tier=2, pets=[["Cloud Puppy (Rare)", "puppy", "Rare"], ["Galaxy Shark (Epic)", "shark", "Epic"]],
             others=[["fox", "Uncommon"], ["chick", "Common"], ["shark", "Epic"], ["dragon", "Mythic"], ["slime", "Common"]]),
    controls=dict(PET_CTL(["Cloud Puppy (Rare)", "Galaxy Shark (Epic)"]), live={"type": "toggle", "label": "Follow my real cursor in the Cursor beat", "value": False}),
    where=WHERE_MENU, subject="Subject: Cloud Puppy; Galaxy Shark shows the swimmer version",
    code=CODE_MENU,
    fix="The pet watches your pointer, fidgets on its own clock and shows off a trick with a wind-up and a landing, so the card "
        "never loops the same two seconds.",
    rig="Uses Body, Head, EarL/R, Tail (+ TailTip on the fox family), legs; the shark uses Jaw, FinL/R, Tail. " + RIG_LIDS,
    now=NOW_MENU,
    plan="Everything T1 has, plus: a set of three fidgets (shake, stretch-yawn, look-around) picked at random every 6-12 s, "
         "head tracking of the pointer while it is over the Pets screen, and a small trick every 12-20 s (spin hop; the shark "
         "chomps at the glass). Rare: blue motes and a floor ring. Epic: purple, plus a sheen across the card and a trail on the "
         "trick (drawn as UI: trails do not render in ViewportFrames).",
    index="Fidget set, pointer tracking, a timed trick with wind-up; motes, rings, Epic sheen and UI trail",
    beats=[
        beat("breathe", "Breathing, motes rise", 1.6, "Fixed 3/4 camera.",
             ["Life layer as T1 (breath 3.2 s, saccades, weight shifts, springy ears and tail). Tail raised 12 deg, sway 7 deg at 0.6 Hz."],
             ["UI (behind the pet, over the card art): rarity motes drift up, about one every 0.2 s.",
              "Epic: a sheen sweeps across the card once (UIGradient offset tween, 0.7 s)."],
             "none",
             jl=[["pet", "Tail", "Tail raised 12 deg"], ["pet", "Head", "Saccades as T1"]]),
        beat("cursor", "Watches your pointer", 1.8, "Fixed; the pointer crosses the grid and lands on PLACE IN PEN.",
             ["Head: tracks the pointer (look spring x1.8): yaw up to 80 deg, pitch -40 to +45 deg; the pointer is cast to a point 9 studs in front of the lens.",
              "Body: turns 30 % toward it. EarL/R: perked 0.7. Tail: wags 14 deg at 3 Hz while the pointer moves."],
             "none", "none",
             jl=[["pet", "Head", "Head tracks the pointer, x1.8"], ["pet", "Body", "Body turns 30 %"]],
             note="Turn on 'Follow my real cursor' and move the mouse over the stage during this beat."),
        beat("fidget", "Fidget: shake", 1.2, "Fixed.",
             ["Four legs: wet-dog shake, Body roll 14 deg at 8 Hz decaying over 1.1 s; Head counter-rolls 60 %; flop ears swing out on each roll (ear spring looseness slider).",
              "Shark: a barrel roll (Body 360 deg in 0.7 s) with fins tucked 30 deg."],
             "UI: 7 cloud puffs (puppy) or bubbles (shark) spray off the body at the start.",
             "Soft fur rustle (new sound) / bubble burst (new).",
             jl=[["pet", "Body", "Body roll 14 deg at 8 Hz"], ["pet", "EarL", "Ears lag and flop", "four"], ["pet", "FinL", "Fins tuck 30 deg", "swim"]]),
        beat("stretch", "Fidget: stretch and yawn", 1.6, "Fixed.",
             ["Four legs: play-bow stretch (chest down 16 deg on the hips, front legs reach +42 deg) for 0.9 s, eyes squeezed shut, ears back, tail up 26 deg with a slow wag.",
              "Then the yawn: head up 30 deg, Jaw open 28 deg on pets that have one, lids closed; a small shiver to finish.",
              "Shark: arches 12 deg, fins spread 30 deg, jaw yawns."],
             "none", "none",
             jl=[["pet", "LegFL", "Front legs reach +42 deg", "four"], ["pet", "Head", "Yawn: head +30 deg"], ["pet", "Jaw", "Jaw 28 deg", "swim"]]),
        beat("trick", "Trick: spin hop", 1.4,
             "Camera tilts up 5 deg and lifts 0.5 studs at the top of the hop so the head stays in frame (frame follows).",
             ["Crouch 0.3 s (squash 0.82, ears pinned back 0.8), hop 1.0 studs with a full 360 deg body spin in 0.75 s, land squash 0.82, wobble.",
              "Tail trails behind on the spin through its spring. Shark: lunges 1.6 studs at the lens and chomps twice (Jaw 34 deg)."],
             ["UI: 8 rarity sparkles at the top of the spin; a floor ring and dust on landing.",
              "Epic: a UI trail follows the tail tip (projected from the rig each frame: Trails cannot render in a ViewportFrame)."],
             "Whirl (0.3) on the spin; RingChime (0.25) on landing; shark: a soft chomp (new).",
             jl=[["pet", "Body", "360 deg spin in 0.75 s"], ["pet", "Tail", "Tail trails on the spin", "four"], ["pet", "Jaw", "Jaw snaps 34 deg x2", "swim"]]),
        beat("pleased", "Pleased with itself", 1.0, "Fixed.",
             ["Head: looks at the lens, tilts 12 deg; slow blink. Body: chest out 5 deg. Tail: wags 20 deg at 2.6 Hz."],
             "none", "PetGreet (0.25).",
             jl=[["pet", "Head", "Head tilt 12 deg"], ["pet", "Tail", "Wag 20 deg at 2.6 Hz", "four"]]),
        beat("rest", "Rest", 1.6, "Fixed.", ["Back to the life layer; head keeps loose eye contact (look spring x0.7)."], "none", "none"),
    ])

MENU_T3 = dict(
    file="v1-02-menu-idle-t3-legends.html", name="Menu idle: T3 Legends (Legendary, Mythic)", scene="menu.js", tier=3,
    cfg=dict(tier=3, pets=[["Storm Dragon (Mythic)", "dragon", "Mythic"], ["Cosmic Lion (Legendary)", "lion", "Legendary"], ["Crater Golem (Legendary)", "golem", "Legendary"]],
             others=[["puppy", "Rare"], ["lion", "Legendary"], ["fox", "Uncommon"], ["shark", "Epic"], ["chick", "Common"]]),
    controls=PET_CTL(["Storm Dragon (Mythic)", "Cosmic Lion (Legendary)", "Crater Golem (Legendary)"]),
    where=WHERE_MENU, subject="Subject: Storm Dragon; Cosmic Lion (no wings) and Crater Golem (arms) show the same beat on other bodies",
    code=CODE_MENU,
    fix="A legend performs: it catches your eye, winds up, rears out of the card and roars, lands with weight and holds a proud "
        "pose. Every move has anticipation and follow-through, and the effects hit on the roar, not all the time.",
    rig="Uses Body, Head, Jaw, EarL/R (horns), Tail, legs, WingL/R (dragon), ArmL/R (golem). " + RIG_LIDS +
        " Optional later: Tail + TailTip and inner/outer wing segments for T3+ so tails curl and wings fold.",
    now=NOW_MENU + " PetStyles has species tricks (roar, backflip) but they play in the pen only and use the same sine clock.",
    plan="T2's layers plus a signature trick every 12-20 s: catch the viewer's eye, wind up, rear and roar (it breaks out of "
         "the card: the ViewportFrame is bigger than the art), land, proud pose. Legendary: gold rays behind the pet that flare on "
         "the roar. Mythic: pink motes orbiting the pet, passing in front and behind. Both: a rarity rim on the outline during "
         "the roar and the proud pose, and a card shake on the roar.",
    index="Signature trick: eye contact, wind-up, rear-and-roar out of the card, landing, proud pose; rays or orbit motes",
    beats=[
        beat("smoulder", "Smouldering idle", 1.8, "Fixed 3/4 camera.",
             ["Breath slows to 4 s and deepens 30 %; saccades as T1; tail sways 6 deg at 0.35 Hz."],
             ["UI (behind the pet): Legendary gold rays turn slowly (8 deg/s); Mythic: 4 pink motes orbit the pet, drawn behind it on the far side and in front on the near side (two UI layers, one under and one over the ViewportFrame).",
              "UI: rarity motes drift up."],
             "none",
             jl=[["pet", "Body", "Breath 4 s, 30 % deeper"]]),
        beat("eye", "Catches your eye", 0.9, "Camera pushes in 4 %.",
             ["Head: turns to the lens slowly and deliberately (look spring x1.1). Lids drop to 38 %: a confident squint.",
              "EarL/R (horns on the dragon): one flick back. No saccades: it is staring."],
             "none", "none",
             jl=[["pet", "Head", "Head to the lens, slow (x1.1)"], ["pet", "LidL", "Lids 38 %: squint"]]),
        beat("windup", "Wind-up", 0.8, "Camera eases back to 1.0; the card darkens 25 % at the edges.",
             ["Body: crouches to 0.87 and tips 8 deg forward. Head: down 14 deg, still on the lens. Wings fold down 34 deg.",
              "Tail: lashes 22 deg side to side. Ears back 0.5."],
             "UI: the rays dim to 40 % and slow down (the effects hold their breath too); vignette 25 %.",
             "Charge (0.25), rising.",
             jl=[["pet", "Body", "Crouch 0.87, 8 deg forward"], ["pet", "Tail", "Tail lashes 22 deg"], ["pet", "WingL", "Wings fold 34 deg", "flyer"]]),
        beat("roar", "Rears out of the card and roars", 1.2,
             "Camera pushes in 10 % and tilts up 3 deg; the head is allowed to break out over the card's top edge (the ViewportFrame is taller than the art); 0.25 s card shake on the roar.",
             ["Four legs: rears 40 deg on the hips in 0.2 s, front legs paw the air (+40 deg, 2.9 Hz); moves 1.1 studs toward the lens so the head breaks the card's top edge.",
              "Head +26 deg; Jaw opens 32 deg at 0.25 s and trembles (head roll 3.5 deg at 7 Hz) while it holds. Wings flare +24 deg past their rest and beat 22 deg at 3 Hz. Tail up 32 deg.",
              "Golem: both arms up 125 deg and out 40 deg. Swimmers: rise 0.4 studs and arch 24 deg."],
             ["UI: two rings from the mouth (rarity colour and white), 10 sparks in a star, rays flare to 3.4x and spin 5x; outline rim in the rarity colour.",
              "UI: wing-tip trails (dragon), projected from the rig."],
             "RevealLegendary or RevealMythic sting at 0.2 volume, plus a species roar (new: search 'dragon roar' / 'lion roar' / 'rock roar').",
             jl=[["pet", "Jaw", "Jaw 32 deg + tremble"], ["pet", "LegFL", "Front legs paw at 2.9 Hz", "four|flyer"], ["pet", "WingL", "Wings +24 deg, beat 3 Hz", "flyer"], ["pet", "ArmL", "Arms up 125 deg", "biped"]]),
        beat("land", "Lands with weight", 0.6, "Camera eases back to 1.03; a smaller card shake on the landing.",
             ["Front legs drop; squash 0.8 on contact; Jaw snaps shut (6 Hz spring); moves back into the card."],
             "UI: dust and a rarity floor ring at the feet; the rim fades out.",
             "BodyThud (0.4).",
             jl=[["pet", "Body", "Squash 0.8 on contact"]]),
        beat("proud", "Proud pose", 1.4, "Camera turns 6 deg to show the profile.",
             ["Chest out (body -8 deg), head up 10 deg and turned 30 deg to a 3/4 profile, lids 28 %, tail up 22 deg, wings half open 14 deg."],
             "UI: rim glow 80 %, rays at 1.6x; 4 star pops around the pet at 0.25 s.",
             "RingChime (0.2).",
             jl=[["pet", "Head", "Head 3/4 profile, +10 deg"], ["pet", "Tail", "Tail up 22 deg"]]),
        beat("settle", "Settles", 1.4, "Camera back to rest.", ["Squint relaxes; back to the smouldering idle."], "UI: rim off; rays back to idle.", "none"),
    ])

MENU_T4 = dict(
    file="v1-02-menu-idle-t4-ascended.html", name="Menu idle: T4 Ascended (Sacred to Supreme)", scene="menu.js", tier=4,
    cfg=dict(tier=4, pets=[["Hoplite Boar", "boar", "Sacred"], ["Loom Spider", "spider", "Sacred"]],
             motifs=["Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme"],
             others=[["dragon", "Mythic"], ["lion", "Legendary"], ["puppy", "Rare"], ["fox", "Uncommon"], ["kitsune", "Secret"]]),
    controls=dict(PET_CTL(["Hoplite Boar", "Loom Spider"], "Body"),
                  motif={"type": "select", "label": "Rarity motif (accessory and effects)", "options": ["Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme"], "value": "Sacred"}),
    where=WHERE_MENU, subject="Body: Hoplite Boar or Loom Spider; the Rarity motif control swaps the accessory and effects for each of the six rarities",
    code=CODE_MENU,
    fix="The accessory becomes a second character: it lags, tips, flips and lands with a clink. The pet floats, blesses the "
        "viewer and comes back down, so the top rarities feel weightless and holy instead of stiff.",
    rig="Uses Body, Head, legs, the accessory part on its own Joint (Halo, Star, Ring, Planet, Crown: already separate parts on every "
        "Sacred-Supreme sculpt). " + RIG_LIDS,
    now=NOW_MENU + " The halo, star, ring and planet parts spin at a fixed rate (Motion 'spin', 1.4 rad/s) and nothing else.",
    plan="T3's layers plus: a hover (5 % of height, up to 24 % on its beats), an accessory on springs that lags every head move, "
         "flips and lands with a clink, and a blessing pose. Each rarity has its own motif: Sacred gold feathers and a light shaft, "
         "Divine sunburst, Celestial star twinkles, Eternal afterimages (extra posed clones in the WorldModel), Cosmic planet orbit "
         "and nebula, Supreme crown and rainbow rings.",
    index="Hover, accessory as a second character, blessing; one motif per rarity (switchable)",
    beats=[
        beat("hallowed", "Hallowed idle", 1.8, "Fixed; camera 0.25 studs higher.",
             ["Hovers at 5 % of its height; legs dangle (front -8 deg, hind -16 deg, knees soft). Breath 4.4 s.",
              "Accessory: spins 22 deg/s, bobs on a spring (1.8 Hz) and counter-tilts 80 % against every head pitch."],
             ["UI motif idle: Celestial star twinkles around the card; others quiet until their beat.",
              "3D: the accessory part itself (it is part of the model)."],
             "none",
             jl=[["pet", "AccB0", "Accessory spring 1.7 Hz"], ["pet", "LegFL", "Legs dangle", "four"]]),
        beat("tilt", "Head tilt, the accessory lags", 1.0, "Fixed.",
             ["Head: turns to the lens and tilts 20 deg. Accessory: follows 0.15 s late, over-tilts (spring damping 0.26), then rights itself with a wobble."],
             "UI: a small 'clink' when it settles (sound cue).", "RingChime (0.15) as the clink.",
             jl=[["pet", "Head", "Head tilt 20 deg"], ["pet", "AccB0", "Accessory lags 0.15 s, wobbles"]]),
        beat("rise", "Rises", 1.0, "Camera lifts 0.6 studs with it.",
             ["Hover rises from 5 % to 24 % of its height (ease in-out). Ears float up 0.4, tail droops 14 deg, legs hang."],
             "UI: a soft light shaft fades in behind the pet (gradient wedge, additive).", "WakeChime (0.2).",
             jl=[["pet", "Body", "Hover 5 % -> 24 %"]]),
        beat("acc", "The accessory performs", 1.4, "Fixed, raised.",
             ["Accessory: flips 360 deg over 0.6 s while rising 0.5 studs, spins 300 deg/s at the peak, drops back and lands on the head: the head dips 8 deg under it; clink.",
              "Cosmic: the planet's orbit speeds up 10x and settles. Eternal: afterimages trail the move."],
             "UI: 6 motif sparkles where it lands. Eternal: 3D afterimages (3 posed clones from 0.1, 0.2, 0.3 s ago, faded).",
             "RingChime (0.25) on the landing.",
             jl=[["pet", "AccB0", "Flip 360 deg, lands, clink"], ["pet", "Head", "Head dips 8 deg under it"]]),
        beat("bless", "Blessing", 1.2, "Camera pushes in 6 %.",
             ["Head: bows 20 deg, then lifts 14 deg; lids close (serene). The body brightens 35 % (colour tint) as the blessing lands."],
             ["UI: a ring burst plus the motif burst: Sacred gold feathers, Divine sunburst, Celestial star burst, Eternal echo burst, Cosmic nebula swirl, Supreme rainbow rings."],
             "WakeChime (0.3) + a choir pad (new: search 'angelic choir short').",
             jl=[["pet", "Head", "Bow 20 deg, lift 14 deg"], ["pet", "LidL", "Lids closed: serene"]]),
        beat("descend", "Descends", 1.0, "Camera comes back down.",
             ["Hover returns from 24 % to 5 %; legs reach for the floor at the end."],
             "UI: a soft motif ring at the feet on touchdown; the shaft fades.", "none",
             jl=[["pet", "Body", "Hover 24 % -> 5 %"]]),
        beat("settle", "Settles", 1.4, "Fixed.", ["Back to the hallowed idle."], "none", "none"),
    ])

MENU_T5 = dict(
    file="v1-02-menu-idle-t5-secret.html", name="Menu idle: T5 Secret", scene="menu.js", tier=5,
    cfg=dict(tier=5, pets=[["Void Kitsune", "kitsune", "Secret"], ["Tesla Eel", "eel", "Secret"]],
             others=[["dragon", "Mythic"], ["boar", "Sacred"], ["lion", "Legendary"], ["puppy", "Rare"], ["fox", "Uncommon"]]),
    controls=PET_CTL(["Void Kitsune", "Tesla Eel"]),
    where=WHERE_MENU, subject="Subject: Void Kitsune; Tesla Eel shows the serpent version",
    code=CODE_MENU,
    fix="It knows you are there. It stares into the lens, slow-blinks, steps up to the glass and taps it, blinks out and "
        "reappears on the edge of the frame. Stillness is used as a move.",
    rig="Uses Body, Head, the three tails (TailL, Tail, TailR) and the Core ring on the kitsune; Tail, Tail2, Tail3 on the eel. " + RIG_LIDS,
    now=NOW_MENU,
    plan="Secret pets do less, on purpose: no saccades, a locked stare, tails that move on their own. Then they break the fourth "
         "wall: step toward the glass until the pet overlaps the card's frame, tap the screen (UI ripples and a hairline crack on "
         "the 'glass'), vanish and reappear peeking from the frame's corner. Dark teal palette, a deeper vignette.",
    index="Locked stare, slow blink, steps up and taps the glass, blinks out and reappears on the frame edge",
    beats=[
        beat("watch", "Watching you", 2.0, "Fixed 3/4 camera; 35 % vignette (dark teal).",
             ["Head: locked on the lens (look spring x0.7), no saccades (micro 15 %), breath at 60 %. Lids 12 % (a heavy, calm look). No blinking during the stare.",
              "Tails: keep moving on their own (fan 40 %, phase-offset sway): the only thing alive besides the breath."],
             "UI: dark teal motes drift up behind the pet; vignette.", "none (silence)",
             jl=[["pet", "Head", "Locked stare, no saccades"], ["pet", "TailL", "Tails sway on their own", "four"]]),
        beat("slowblink", "Slow blink", 1.0, "Fixed.",
             ["LidL/R: close over 0.33 s, hold 0.24 s, open 0.35 s. Head dips 5 deg with the lids. The Core ring above the head dims while the eyes are shut."],
             "none", "none",
             jl=[["pet", "LidL", "0.33 / 0.24 / 0.35 s"]]),
        beat("step", "Steps up to the glass", 1.0, "The camera holds still, so the pet grows in frame and overlaps the card's edge (pop-out).",
             ["Walks 1.9 studs toward the lens; the gait comes from the distance covered, so the feet do not slide. Head stays locked."],
             "none", "a soft footstep (new).",
             jl=[["pet", "Head", "Head locked while walking"]]),
        beat("tap", "Taps the glass", 1.2, "Fixed: the pet is now against the 'screen'.",
             ["LegFL lifts +82 deg toward the lens and taps twice (+16 deg each, at 0.35 and 0.65 of the beat); body leans 5 deg; head tilts 15 deg between the taps.",
              "Eel: the tail tip taps instead."],
             "UI (over everything: the screen itself): 3 teal ripples per tap where the paw meets the glass, and a hairline crack that grows with each tap.",
             "Glass tap x2 (new: search 'glass tap' with tools/audio_search.py).",
             jl=[["pet", "LegFL", "LegFL +82 deg, two taps", "four"], ["pet", "Head", "Head tilt 15 deg between taps"]]),
        beat("vanish", "Blinks out", 0.6, "Vignette pulses to 70 %.",
             ["Body squeezes to 10 % width and stretches 35 % taller, fading out over 0.3 s."],
             "UI: 12 teal shards implode toward the body. 3D: the model's transparency goes to 1.", "Whoosh in reverse (new).",
             jl=[["pet", "Body", "Squeeze to 10 % width"]]),
        beat("reappear", "Reappears on the frame's edge", 1.2,
             "The ViewportFrame is larger than the card, so the pet can sit on the card's top corner, outside the art.",
             ["Appears at the card's top-right corner, peeking: head rolled -34 deg, looking at the lens. At 0.62 of the beat it hops back to the centre (0.6 studs arc)."],
             "UI: a teal ring where it appears; the crack fades.", "a soft pop (RevealPop at 0.15).",
             jl=[["pet", "Head", "Peek: head roll -34 deg"]]),
        beat("return", "Back to watching", 1.2, "Fixed.", ["Locked stare again, then one slow blink to close the loop."], "none", "none"),
    ])


# ---------------------------------------------------------------------------------------------- pen life, one per tier
CODE_PEN = ("Today: PenWalk (6 s slots from the server clock + seed: even slots move, odd slots rest with look / sit / fuss / trick; "
            "looks at a player only inside 12 studs during a 'look' rest), PetGait (walk, trot, bound, hop; sit, lie, perk; leg IK), "
            "PetStyles (species idle + a trick every 8-18 s), PetVisualController.posePen / stepPens (LOD 45 / 90 / 160 studs).")
NOW_PEN = ("Every pet walks and stops on the same 6 s timetable from the server clock, tricks run on one sine clock, and nothing "
           "blinks, sleeps, plays with another pet or reacts to the player beyond a head turn inside 12 studs during a rest slot.")
RIG_PEN = ("Same parts as the menu boards. Sleep, slow blinks and the one-open-eye sleep need LidL/LidR (the one rig change). The run "
           "to the fence, play with a neighbour and the neighbours' reactions are local detours from the PenWalk path (client only; "
           "the server path stays the source of truth and the pet walks back onto it).")
WHERE_PEN = "Hub pen, seen from the path outside the front fence"
CAM_NOTE = "Board camera only: in game the player's own camera sees this, so the pet plays its big moments toward the player (it comes to the fence, it faces them)."

PEN_T1 = dict(
    file="v1-04-pen-life-t1-pals.html", name="Pen life: T1 Pals (Common, Uncommon)", scene="pen.js", tier=1,
    cfg=dict(tier=1, pets=[["Prism Fox (Uncommon)", "fox", "Uncommon"], ["Sky Chick (Common)", "chick", "Common"], ["Cloud Slime (Common)", "slime", "Common"]]),
    controls=PET_CTL(["Prism Fox (Uncommon)", "Sky Chick (Common)", "Cloud Slime (Common)"], "Pet"),
    where=WHERE_PEN, subject="Subject: Prism Fox; a Sky Chick pecks and a Cloud Slime idles nearby. " + CAM_NOTE,
    code=CODE_PEN,
    fix="The pet has a day: it wanders and sniffs, notices you, runs to the fence to greet you, grooms and curls up to sleep. "
        "Every move uses the life layer (breath, blinks, saccades, springy ears and tail), so even a walk looks alive.",
    rig=RIG_PEN, now=NOW_PEN,
    plan="A T1 pet's pen loop: wander with a scanning head, sniff, notice a player on the path (ears first, then the head, a '!' "
         "over it), run to the fence, greet with paws on the rail and a fast wag, trot back looking over its shoulder, groom, "
         "circle once in the nest and sleep with z's. Uncommon adds green sparkles to the greeting.",
    index="Wander, sniff, notice you, run to the fence, greet, groom, sleep in the nest",
    beats=[
        beat("wander", "Wanders", 2.4, "Near LOD (inside 45 studs): full rig and life layer at 60 Hz.",
             ["Walks a curved path at 3 studs/s; the gait phase comes from the distance covered (no foot sliding).",
              "Head scans 22 deg side to side at 0.33 Hz on top of the saccades; tail up 14 deg, swaying 8 deg at 1.6 Hz; ears bounce with each step through their springs."],
             "WORLD: the rarity disc under each pet (as built).", "soft footsteps (new: search 'small paw steps').",
             jl=[["pet", "Head", "Head scans 22 deg"], ["pet", "Tail", "Tail sways 8 deg"]]),
        beat("sniff", "Sniffs the ground", 1.6, "Near.",
             ["Head down 38 deg, nose bobs 4 deg at 4 Hz, sways 12 deg; tail up 18 deg with a slow wag; LegFL scrapes once (+22 deg)."],
             "none", "sniff (new: search 'dog sniff short').",
             jl=[["pet", "Head", "Nose bobs 4 deg at 4 Hz"], ["pet", "LegFL", "One scrape", "four"]]),
        beat("notice", "Notices you on the path", 0.8, "The player enters on the path (any distance up to 40 studs, not only 12).",
             ["Ears perk first, then the head snaps to the player (look spring x2.3), the body turns 25 %; a held breath for a beat."],
             "WORLD: a '!' BillboardGui pops over the head for 0.6 s.", "PetGreet (0.3), pitched up.",
             jl=[["pet", "EarL", "Ears first", "four"], ["pet", "Head", "Head snaps to you"]]),
        beat("run", "Runs to the fence", 1.6, "Near.",
             ["Bounds to the fence nearest the player at about 6 studs/s: the gait speeds up from the distance covered; ears pinned back 0.6 by the speed; tail streams up 20 deg and wags 18 deg; head stays on the player."],
             "WORLD: small dust puffs at the foot plants (ParticleEmitter:Emit(2) per plant).", "quick paw steps.",
             jl=[["pet", "EarL", "Ears back from speed", "four"], ["pet", "Head", "Head locked on you"]]),
        beat("greet", "Greets you at the fence", 1.6, "Near; the board camera moves in.",
             ["Four legs: rears 62 % with the front paws on the rail; birds and round pets hop in place.",
              "Head on the player, tail wags 30 deg at 5 Hz, ears perked. The player waves back (as an emote)."],
             ["WORLD: two hearts float up from the head (BillboardGui).", "Uncommon: 7 green sparkles (ParticleEmitter burst)."],
             "PetGreet (0.35); a happy yip (new).",
             jl=[["pet", "LegFL", "Paws on the rail", "four"], ["pet", "Tail", "Wag 30 deg at 5 Hz", "four"]]),
        beat("back", "Trots back, looks back", 1.2, "Near.",
             ["Trots back toward the middle; the head keeps looking back at the player over its shoulder (head yaw up to 80 deg) until the turn is too far, then lets go."],
             "none", "paw steps.",
             jl=[["pet", "Head", "Looks back over the shoulder"]]),
        beat("groom", "Sits and grooms", 1.8, "Near; the board camera moves in.",
             ["Sits; LegFL lifts +55 deg, ShinFL +40 deg; head down 30 deg to the paw and nibbles (6 deg at 5 Hz); lids half closed. Bird: preens its wing."],
             "none", "none",
             jl=[["pet", "LegFL", "Paw up +55 deg", "four"], ["pet", "Head", "Nibbles at 5 Hz"]]),
        beat("sleep", "Curls up in the nest", 2.4, "Near; the board camera moves in over the nest.",
             ["Walks into the nest, circles once in place (one full turn in 0.5 s), lies down: legs fold, head down 16 deg and turned 30 deg, tail wraps 60 deg round the body.",
              "Lids close over 0.3 s; breath slows to 5.2 s and doubles in depth; no saccades."],
             "WORLD: z's float up from the head every 0.8 s (BillboardGui).", "a soft sigh (new); snore loop at 0.1 (new).",
             jl=[["pet", "Tail", "Tail wraps 60 deg"], ["pet", "LidL", "Lids closed"], ["pet", "Body", "Breath 5.2 s, deeper"]]),
    ])

PEN_T2 = dict(
    file="v1-04-pen-life-t2-show-offs.html", name="Pen life: T2 Show-offs (Rare, Epic)", scene="pen.js", tier=2,
    cfg=dict(tier=2, pets=[["Cloud Puppy (Rare)", "puppy", "Rare"], ["Galaxy Shark (Epic)", "shark", "Epic"]]),
    controls=PET_CTL(["Cloud Puppy (Rare)", "Galaxy Shark (Epic)"], "Pet"),
    where=WHERE_PEN, subject="Subject: Cloud Puppy and its friend, a Prism Fox. " + CAM_NOTE,
    code=CODE_PEN,
    fix="T2 pets play with each other: they spot a friend, play-bow, chase a loop, bump and tumble, show off a trick for you and "
        "nap in a heap. The pen looks like a group of animals, not pets on separate timetables.",
    rig=RIG_PEN, now=NOW_PEN,
    plan="A T2 loop: a fidgety walk (stops, shakes), spotting a friend, a play-bow answered by the friend, a chase around the pen, "
         "a bump and tumble, a trick for the player when they stop at the fence, a proud wag, and a nap in a heap with the friend. "
         "Rare: blue sparkles and rings. Epic: purple, and a Trail on the trick.",
    index="Spots a friend, play-bow, chase, tumble, trick for you, nap in a heap",
    beats=[
        beat("fidget", "Fidgety walk", 2.0, "Near.",
             ["Walks with a bounce (squash 3 % at 14 Hz), stops halfway for a quick shake (roll 10 deg at 9 Hz), head scanning 30 deg, tail up 18 deg wagging 12 deg."],
             "none", "paw steps; a fur shake (new).",
             jl=[["pet", "Head", "Head scans 30 deg"], ["pet", "Body", "Bouncy step, a shake"]]),
        beat("spot", "Spots its friend", 0.8, "Near.",
             ["Ears perk, head snaps to the friend, the body turns 50 %; the friend looks back."],
             "none", "none",
             jl=[["pet", "Head", "Head to the friend"]]),
        beat("bow", "Play-bow, answered", 1.0, "Near.",
             ["Play-bow: chest down 16 deg on the hips, front legs forward, tail up 30 deg wagging 30 deg at 5 Hz, a 4 % bounce. The friend bows back 0.25 s later."],
             "none", "a playful yip (new).",
             jl=[["pet", "LegFL", "Front legs forward", "four"], ["pet", "Tail", "Wag 30 deg at 5 Hz", "four"]]),
        beat("chase", "Chase", 2.0, "Near; the board camera pulls back to hold both.",
             ["The friend runs a loop round the pen; the pet chases 0.1 of the loop behind with its head locked on the friend. Both: ears back 0.5, tails wagging 24 deg at 5 Hz, gait from the distance covered."],
             "WORLD: dust at foot plants.", "running paws.",
             jl=[["pet", "Head", "Locked on the friend"]]),
        beat("tumble", "Bump and tumble", 1.2, "Near; the board camera moves in.",
             ["Both roll over: body roll 360 deg in 0.6 s with a 0.25 stud bounce; legs fold up mid-roll; the friend rolls 0.1 s later."],
             "WORLD: 9 rarity sparkles and a ground ring where they meet.", "BodyThud (0.25); a squeak (new).",
             jl=[["pet", "Body", "Roll 360 deg"]]),
        beat("trick", "Trick for you", 1.4, "Near; the player stops at the fence.",
             ["Turns to the player and does its trick: crouch, 1.1 stud hop with a 360 deg spin, land squash; head on the player before and after the spin."],
             ["WORLD: rarity sparkles at the top, a ground ring and dust on landing.", "Epic: a Trail on the tail tip (WORLD Trail)."],
             "Whirl (0.3); RingChime (0.25) on landing.",
             jl=[["pet", "Body", "Spin 360 deg, 1.1 studs"], ["pet", "Tail", "Trail on the tail", "four"]]),
        beat("proud", "Proud wag", 1.0, "Near.",
             ["Looks at the player, tilts 12 deg, wags 20 deg at 3 Hz. The player claps."],
             "none", "PetGreet (0.3).",
             jl=[["pet", "Head", "Head tilt 12 deg"]]),
        beat("nap", "Nap in a heap", 2.2, "Near; the board camera moves in.",
             ["Walks to the friend and lies down against it; both sleep: lids closed, breath 5.2 s, tails wrapped. Heads turn toward each other."],
             "WORLD: z's from between them.", "two soft sighs (new).",
             jl=[["pet", "LidL", "Asleep"]]),
    ])

PEN_T3 = dict(
    file="v1-04-pen-life-t3-legends.html", name="Pen life: T3 Legends (Legendary, Mythic)", scene="pen.js", tier=3,
    cfg=dict(tier=3, pets=[["Storm Dragon (Mythic)", "dragon", "Mythic"], ["Cosmic Lion (Legendary)", "lion", "Legendary"]]),
    controls=PET_CTL(["Storm Dragon (Mythic)", "Cosmic Lion (Legendary)"], "Pet"),
    where=WHERE_PEN, subject="Subject: Storm Dragon on a rock prop; a chick, a fox and a puppy watch. " + CAM_NOTE,
    code=CODE_PEN,
    fix="A legend owns the pen: it patrols leaving glowing prints, climbs the rock, poses, and its signature leap lands with a "
        "shockwave that makes the other pets flinch and then watch it. Other pets reacting is what makes it feel big.",
    rig=RIG_PEN + " Optional later for T3+: Tail + TailTip and inner/outer wings.",
    now=NOW_PEN,
    plan="A T3 loop: a slow, heavy patrol (body roll 3 deg per step) with glowing footprints, a hop onto the rock, a proud pose "
         "in the wind, a wind-up while the neighbours turn to look, a big leap down with wing-tip trails and sparks, a landing "
         "shockwave (neighbours flinch), a proud hold with a rarity outline (Highlight), then sleep curled up with embers.",
    index="Patrol with glowing prints, perch, pose, leap, landing shockwave, neighbours flinch and watch",
    beats=[
        beat("patrol", "Patrols the back", 2.4, "Near.",
             ["Walks at 2 studs/s with weight: body roll 3 deg on each step, head sweeping 18 deg slowly, breath 4 s, tail low (6 deg)."],
             ["WORLD: a glowing footprint at every foot plant (a flat neon part or decal, fades over 1.6 s).", "WORLD: rarity motes rise from the body."],
             "heavy steps (new: search 'heavy creature footstep').",
             jl=[["pet", "Body", "Roll 3 deg per step"], ["pet", "Head", "Slow 18 deg sweep"]]),
        beat("perch", "Hops onto the rock", 1.2, "Near.",
             ["Crouch, hop 1.6 studs up and over onto the 1.5 stud rock; land squash."],
             "WORLD: dust on the rock.", "BodyThud (0.3).",
             jl=[["pet", "Body", "Hop onto the rock"]]),
        beat("pose", "Poses in the wind", 1.2, "Near; the board camera moves in.",
             ["Proud pose on the rock: chest out 8 deg, head up 10 deg and turned to the pen, lids 28 %, wings half open (+18 deg), tail up 22 deg."],
             "WORLD: wind streaks (a few white motes blowing past).", "wind gust (new).",
             jl=[["pet", "Head", "Surveys the pen"], ["pet", "WingL", "Wings half open", "flyer"]]),
        beat("windup", "Wind-up; the pen looks up", 0.8, "Near; the board camera pulls back.",
             ["Crouches to 0.86, tips 8 deg forward, wings fold down 34 deg, tail lashes 24 deg at 1.6 Hz, ears back.",
              "Neighbours: all three turn their heads to it (look spring x1.2)."],
             "none", "Charge (0.25).",
             jl=[["pet", "Tail", "Tail lashes 24 deg"], ["chick", "Head", "Neighbours look up"]]),
        beat("leap", "The leap", 1.0, "Near; the board camera pulls back to hold the arc.",
             ["Leaps from the rock to the middle of the pen: a 3.6 stud arc; wings beat 50 deg at 5 Hz; ears back, tail streaming 25 deg."],
             ["WORLD: Trails on both wing tips (lion: on the tail) in the rarity colour.", "WORLD: small electric sparks around it."],
             "WingFlapBig (0.3) per beat; a roar (new).",
             jl=[["pet", "WingL", "Wings beat 50 deg at 5 Hz", "flyer"]]),
        beat("land", "Lands: shockwave; neighbours flinch", 0.8, "Near; a 0.3 s camera shake (only for players within 40 studs).",
             ["Lands with squash 0.78, wings down 10 deg.",
              "Neighbours flinch: squash 0.84, ears pinned, a 0.35 stud hop back, then recover over 0.5 s."],
             "WORLD: two ground rings (rarity colour and white) and a dust ring.", "BodyThud (0.5) + a low boom (new).",
             jl=[["pet", "Body", "Squash 0.78"], ["fox", "Body", "Neighbour flinches"]]),
        beat("proud", "Proud hold", 1.2, "Near; the board camera moves in.",
             ["Proud pose facing the path; all neighbours stare at it."],
             "WORLD: a Highlight in the rarity colour (outline only) for the hold.", "RingChime (0.2).",
             jl=[["pet", "Head", "3/4 profile"]]),
        beat("sleep", "Sleeps curled up", 2.2, "Near; the board camera moves in.",
             ["Lies down, head down and turned; wings fold back 68 deg along the body and settle onto the back (a new fold pose on the wing joint); tail wrapped; lids closed; breath 5.2 s."],
             "WORLD: orange embers drift up; z's.", "a slow, deep breathing loop (new).",
             jl=[["pet", "WingL", "Wings fold back", "flyer"], ["pet", "LidL", "Asleep"]]),
    ])

PEN_T4 = dict(
    file="v1-04-pen-life-t4-ascended.html", name="Pen life: T4 Ascended (Sacred to Supreme)", scene="pen.js", tier=4,
    cfg=dict(tier=4, pets=[["Hoplite Boar", "boar", "Sacred"], ["Loom Spider", "spider", "Sacred"]], motifs=["Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme"]),
    controls=dict(PET_CTL(["Hoplite Boar", "Loom Spider"], "Body"),
                  motif={"type": "select", "label": "Rarity motif (accessory and effects)", "options": ["Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme"], "value": "Sacred"}),
    where=WHERE_PEN, subject="Body: Hoplite Boar or Loom Spider; the motif control swaps the accessory and effects. " + CAM_NOTE,
    code=CODE_PEN,
    fix="An ascended pet floats through the pen and blesses a smaller pet, its halo turns to you before its head does, and it "
        "rises into a light shaft for its show. The other pets bow when it sits. It feels holy, not stiff.",
    rig=RIG_PEN + " The accessory (Halo, Star, Ring, Planet, Crown) is already a separate part on its own Joint on every Sacred-Supreme sculpt.",
    now=NOW_PEN,
    plan="A T4 loop: a hovering stroll (0.25 studs up) leaving motif motes, a blessing for a Common pet (the halo leans toward it, a "
         "Beam of light flows, the chick perks up and hops and keeps a sparkle aura), a notice where the halo turns first, a rise "
         "into a light shaft, the accessory show (flip, spin, motif burst), the descent, a regal sit (the others bow) and sleep "
         "with the halo lowered like a night-light.",
    index="Hovering stroll, blesses a small pet, halo turns before the head, rises for an accessory show, neighbours bow",
    beats=[
        beat("stroll", "Hovering stroll", 2.2, "Near.",
             ["Hovers 0.25 studs; legs swing loosely in the air; head sweeps 15 deg; breath 4.4 s; the accessory bobs and lags on its springs."],
             "WORLD: motif motes drift up from the body (ParticleEmitter, 2-3 a second).", "a soft hum (new).",
             jl=[["pet", "AccB0", "Accessory bobs and lags"]]),
        beat("bless", "Blesses a small pet", 1.4, "Near; the board camera moves in.",
             ["Turns to the chick; the accessory leans 18 deg toward it; a Beam flows from the accessory to the chick (0.4 s); the chick stops pecking, perks up and hops."],
             ["WORLD: Beam (animated texture) from the accessory to the chick; 8 sparkles on the chick; the chick keeps a sparkle aura for 2.5 s."],
             "WakeChime (0.3).",
             jl=[["pet", "AccB0", "Accessory leans 18 deg"], ["chick", "Body", "Blessed: hops"]]),
        beat("notice", "Notices you: the halo turns first", 1.0, "Near; the player arrives on the path.",
             ["The accessory tips 22 deg toward the player and dips 0.15 studs; 0.3 s later the head turns (look spring x1.4) and the body turns 35 %."],
             "none", "RingChime (0.15).",
             jl=[["pet", "AccB0", "Accessory turns first"], ["pet", "Head", "Head 0.3 s later"]]),
        beat("levitate", "Rises into a light shaft", 1.2, "Near.",
             ["Rises from 0.25 to 1.6 studs (ease in-out); legs dangle; ears float."],
             "WORLD: a light shaft from above (a neon wedge part, additive look, 35 % transparent).", "WakeChime (0.25), rising.",
             jl=[["pet", "Body", "Hover 0.25 -> 1.6 studs"]]),
        beat("show", "The accessory show", 1.4, "Near.",
             ["Accessory: flips 360 deg in 0.6 s while rising 0.6 studs, spins 340 deg/s, lands back; Cosmic: the planet orbit speeds up 10x."],
             ["WORLD: 12 motif sparkles and a ground ring when it lands back.", "Eternal: afterimages (3 transparent clones from 0.1-0.3 s ago)."],
             "RingChime (0.3).",
             jl=[["pet", "AccB0", "Flip 360, spin, land"]]),
        beat("descend", "Descends", 1.0, "Near.", ["Floats down to 0.25 studs; legs reach down at the end."], "WORLD: a soft ring on touchdown; the shaft fades.", "none",
             jl=[["pet", "Body", "Hover 1.6 -> 0.25"]]),
        beat("regal", "Regal sit; the pen bows", 1.2, "Near.",
             ["Sits with its chin up 12 deg, lids 30 %, looking at the player. Neighbours face it and bow their heads 16 deg."],
             "none", "a choir pad (new).",
             jl=[["pet", "Head", "Chin up 12 deg"], ["fox", "Head", "Neighbours bow"]]),
        beat("sleep", "Sleeps under its halo", 2.2, "Near; the board camera moves in.",
             ["Lies down and sleeps (lids, breath 5.2 s). The accessory lowers 0.55 studs and dims like a night-light."],
             "WORLD: the accessory's glow dims to 40 %; z's.", "none",
             jl=[["pet", "AccB0", "Lowers 0.55, dims"]]),
    ])

PEN_T5 = dict(
    file="v1-04-pen-life-t5-secret.html", name="Pen life: T5 Secret", scene="pen.js", tier=5,
    cfg=dict(tier=5, pets=[["Void Kitsune", "kitsune", "Secret"], ["Tesla Eel", "eel", "Secret"]]),
    controls=PET_CTL(["Void Kitsune", "Tesla Eel"], "Pet"),
    where=WHERE_PEN, subject="Subject: Void Kitsune; a fox, a puppy and a chick keep their distance. " + CAM_NOTE,
    code=CODE_PEN,
    fix="A Secret pet behaves differently from everything else in the pen: the others avoid it, it notices you from far away, "
        "blinks across the pen to the fence and walks with you. Stillness and attention are the effect.",
    rig=RIG_PEN,
    now=NOW_PEN,
    plan="A T5 loop: standing still at the back while the others give it room, noticing you from 28+ studs (only the head turns, "
         "slowly), two blink-steps to the fence (vanish, reappear, a fading afterimage left behind), walking along the fence "
         "beside you matching your pace, a slow blink at you, a set piece (a local dark-teal dome, tails fan, eyes glow; this "
         "client only), back to the nest and sleep with one eye open, watching you leave.",
    index="Others keep away; notices you from far; blink-steps to the fence; walks with you; local dome; sleeps one eye open",
    beats=[
        beat("still", "Stillness", 2.0, "Near.",
             ["Stands at the back, nearly motionless: saccades 12 %, breath 60 %, tails sway 40 %. Neighbours inside 11 studs pin their ears and watch it."],
             "WORLD: a dark teal glow on the ground under it.", "none (silence around it: other pets' sounds duck by 50 % near it).",
             jl=[["pet", "Head", "No saccades"], ["fox", "EarL", "Others pin their ears", "four"]]),
        beat("far", "Notices you from far away", 1.0, "Mid LOD for most pens, but a Secret's head turn is always posed.",
             ["Only the head turns, slowly (look spring x0.45), to the player 28+ studs away; the body stays still; tails stop."],
             "none", "none",
             jl=[["pet", "Head", "Slow head turn, body still"]]),
        beat("blink", "Blink-steps to the fence", 1.2, "Near.",
             ["Two steps of 5 studs: squeeze to 10 % width and fade (0.12 s), reappear further on (0.12 s), head locked on the player throughout."],
             "WORLD: an afterimage left at each start point (a teal translucent clone, fades over 0.7 s).", "a soft blip x2 (new).",
             jl=[["pet", "Body", "Squeeze, fade, reappear"]]),
        beat("shadow", "Walks with you", 2.0, "Near; the board camera tracks the player.",
             ["Walks along the inside of the fence at the player's pace, half a stud behind them, head locked on them."],
             "none", "quiet steps in time with the player's.",
             jl=[["pet", "Head", "Locked on you"]]),
        beat("slowblink", "Slow blink at you", 1.0, "Near; the board camera moves in.",
             ["Stops; slow blink (close 0.3 s, hold 0.2 s, open 0.3 s) with a 5 deg head dip."],
             "none", "none",
             jl=[["pet", "LidL", "Slow blink"]]),
        beat("setpiece", "Set piece: the dome", 1.6, "Near.",
             ["Rises 0.5 studs; tails fan fully; eyes glow; teal motes spiral round it."],
             ["WORLD (this client only): a dark teal ForceField sphere round the pet and a ColorCorrection tween for players within 30 studs; 0.4 s in, 0.3 s out.", "Neighbours turn and stare."],
             "RevealSecret sting at 0.2 (or a low drone, new).",
             jl=[["pet", "TailL", "Tails fan out", "four"], ["pet", "EyeL", "Eyes glow"]]),
        beat("home", "Goes back to the nest", 1.2, "Near.", ["Walks to the nest; head still turned to the player as they leave."], "none", "none",
             jl=[["pet", "Head", "Still watching you"]]),
        beat("sleep", "Sleeps with one eye open", 2.2, "Near; the board camera moves in.",
             ["Lies down; LidL closed, LidR stays 45 % open; the head follows the leaving player 60 % (up to 40 deg)."],
             "none", "none",
             jl=[["pet", "LidR", "One eye 45 % open"], ["pet", "Head", "Follows you out"]]),
    ])

# ---------------------------------------------------------------------------------------------- menu reactions
REACT_PICKS = [["Cloud Puppy (Rare, T2)", "puppy", "Rare", 2], ["Prism Fox (Uncommon, T1)", "fox", "Uncommon", 1],
               ["Storm Dragon (Mythic, T3)", "dragon", "Mythic", 3], ["Hoplite Boar (Sacred, T4)", "boar", "Sacred", 4, {"acc": "halo"}],
               ["Void Kitsune (Secret, T5)", "kitsune", "Secret", 5]]
REACT = dict(
    file="v1-03-menu-react.html", name="Menu reactions: hover, select, hello, pop-out, Place in Pen, Lock, Delete", scene="react.js",
    cfg=dict(a=["chick", "Common"], picks=REACT_PICKS, others=[["slime", "Common"], ["shark", "Epic"], ["lion", "Legendary"], ["golem", "Rare"]]),
    controls=PET_CTL([p[0] for p in REACT_PICKS], "Pet the player clicks (sets the tier of its hello)"),
    where="Pets menu: the grid tiles and the stat card",
    subject="Subject: the player's cursor in the Pets menu. A Sky Chick (Common) is selected first; the player then clicks the pet "
            "picked in the control, and that pet's tier sets its hello. The buttons are the card's built 2 x 2 set.",
    code="Today (PetsScreen): a tile's MouseEnter springs its lift to 1.07, MouseLeave back to 1, MouseButton1Down to 0.94; tiles are "
         "Kit.petPicture still pictures; selecting fills the stat card (Kit.petPreview turntable) and its 2 x 2 buttons: PLACE IN PEN / "
         "TAKE OUT, MERGE n/3, LOCK / UNLOCK, DELETE (grey and disabled while the pet is locked or in the pen). Plan: the hovered tile "
         "goes live (one live tile at a time), the card pet is posed every frame and each button fires one reaction on the card pet.",
    fix="Every touch gets an answer from the pet: tiles perk up and look at the cursor, the picked pet drops into the card and says "
        "hello in its tier's way, it leans out of the card toward the cursor and enjoys being pointed at, it cheers when it goes to "
        "the pen, nods at the lock and cowers from the Delete button.",
    rig="Lids (LidL/LidR) for the press squint, the pat squint and the slow blink; every other move uses joints the pets already have. "
        "Code, not rig: the ViewportFrame grows past the card art so the pet can lean out (as on the v1-02 boards), and the shadow "
        "and the outline copy follow the pet every frame.",
    now="The tiles' hover lift and press squash are the only reaction today. The card pet keeps turning on its turntable whatever "
        "the player does; placing, locking or deleting changes only the buttons.",
    plan="Hover: the tile lifts (as built) and its pet looks at the cursor. Press: squash and squint. Select: the old pet hops out, "
         "the new one drops in with a squash, dust and a ring. Hello: the tier's greeting. Pop-out: the pet rears toward the cursor "
         "past the card's edge, and a cursor resting on it earns a happy squint and hearts. Place in Pen: a spin hop and its icon "
         "flies to the pen counter. Lock: a nod and a clink. Hovering Delete (grey while locked): it cowers, then looks smug.",
    index="Tile hover and press, select drop-in, tier hello, pop-out toward the cursor, Place in Pen cheer, Lock nod, Delete cower",
    beats=[
        beat("enter", "Menu opens", 0.5, "Pets menu opens with the Sky Chick selected.",
             ["Tiles pop in one after another (scale up to 1.07 and back to 1, 70 ms apart).",
              "The card pet drops 2.2 studs into the card, lands with a squash to 0.8 and springs back."],
             "3D: a dust puff at its feet (parts, not particles).", "UIClick (open, as built); BodyThud at 0.3 on the landing.",
             jl=[["petA", "Body", "Drops in, squash 0.8"]]),
        beat("track", "Cursor moves over the grid", 1.6, "The hovered tile goes live (one live tile viewport at a time).",
             ["Hovered tile: lift 1.07 (as built); its pet blinks, perks its ears 0.8 and turns its head to the cursor (look spring x2).",
              "Card pet: head and eyes follow the cursor across the screen (aim = a ray from the cursor 9 studs into the viewport), body follows 15 %."],
             "UI: the tile's lift as built.", "none (hover ticks stay as built).",
             jl=[["petA", "Head", "Follows the cursor"], ["tile", "Head", "Hovered tile looks at the cursor"]]),
        beat("press", "Press", 0.2, "The hovered tile.",
             ["Tile scale 0.94 (as built); its pet squashes to 0.86 and squints (lids 0.8)."],
             "UI: as built.", "UIClick."),
        beat("select", "Select: the new pet drops in", 0.7, "Stat card.",
             ["Old pet hops up 3.4 studs with a 120 deg twist and fades out.",
              "New pet drops 3 studs, lands with a squash 0.78 and springs back, ears down 0.3 for the landing; the card pops (scale +3 %)."],
             ["3D: a dust puff at the feet.", "UI: a ring in the rarity colour on the floor of the card (ImageLabel, grows and fades in 0.4 s)."],
             "RevealPop at 0.4; BodyThud at 0.3.",
             jl=[["petB", "Body", "Lands, squash 0.78"]]),
        beat("hello", "Hello in its tier's way", 1.1, "Stat card; the camera stays put.",
             ["First it notices you: ears first, head snaps to the lens.",
              "T1: a happy hop 0.6 studs, tail wag 26 deg at 4.5 Hz. T2: a 360 deg spin hop. T3: rears and roars, jaw 32 deg, wings up 24 deg, "
              "0.8 studs out of the card. T4: rises, the halo flips 360 deg and clinks back on. T5: a slow blink while its tails fan out."],
             ["UI: T1 Uncommon green sparkles; T2 a trail from the tail tip, sparkles and a floor ring; T3 rays behind the card speed up "
              "3x, a ring at the head and a 0.25 s card shake; T4 sparkles at the halo; T5 a dark vignette and teal ripples on the glass.",
              "Nothing here is a ParticleEmitter: all of it is UI drawn above or below the ViewportFrame."],
             "PetGreet; T3 RevealLegendary or RevealMythic (short cut), T4 RingChime, T5 WakeChime.",
             jl=[["petB", "Head", "Greets you"]]),
        beat("popout", "Leans out of the card toward the cursor", 1.6, "Stat card; the ViewportFrame is larger than the card art.",
             ["Cursor moves above the card: the pet rears 75 % toward it (legged; others rise 0.9 studs, bipeds raise both arms) and slides "
              "0.7 studs toward the lens, over the card's edge; ears perked, tail wags 26 deg at 5 Hz.",
              "Cursor rests over its head: lids 0.75 (bliss squint), head up 14 deg and tilted 14 deg into the cursor, a 4 deg nuzzle at 1.4 Hz."],
             ["UI: hearts rise from the cursor every 0.28 s.", "3D: the shadow follows the pet (re-measured every frame)."],
             "PetGreet soft (0.25) once; a purr loop at 0.15 while the cursor rests (new: search 'cat purr short').",
             jl=[["petB", "Head", "Tilts into the cursor 14 deg"], ["petB", "Body", "Rears toward the cursor"]]),
        beat("place", "Place in Pen", 1.2, "Stat card and the PEN counter.",
             ["The button presses to 0.9 (UI). The pet spin-hops 360 deg, 0.8 studs, and lands facing the lens.",
              "Its paw icon flies from the card to the PEN counter (ease in-out), which ticks 3 to 4 with a pulse; the button turns orange "
              "TAKE OUT and Delete goes grey (both as built)."],
             "UI: sparkles at the button, the icon flight, sparkles and a pulse on the counter; a trail from the tail tip on the spin.",
             "UIClick; PickupChime when the icon reaches the counter.",
             jl=[["petB", "Body", "Spin hop 360 deg"]]),
        beat("lockdel", "Lock, then the Delete button", 1.8, "Stat card.",
             ["LOCK: the button presses, a padlock clinks onto its tile, the button turns gold UNLOCK (as built); the pet nods (head down 10 deg and back).",
              "Cursor hovers DELETE (grey: a locked or penned pet cannot be deleted): the pet cowers: ears back, body back 0.9, squash 0.93, "
              "slides 0.35 studs away, trembles 2 deg at 6.5 Hz, eyes wide open, tail tucked 26 deg; the grey button shakes 'no'.",
              "Cursor leaves: it relaxes and looks smug: a squint, head tilt 10 deg, a slow wag."],
             "UI: padlock clink sparkles; the disabled DELETE shakes sideways while hovered.",
             "UIClick; RingChime (lock); a small whimper on the Delete hover (new: search 'small animal whimper').",
             jl=[["petB", "Head", "Nods at the lock"], ["petB", "EarL", "Ears back on Delete", "four"]]),
    ])

# ---------------------------------------------------------------------------------------------- the tier ladder
LADDER_TABLE = """<section class="panel extra"><h3>THE LADDER: EVERY TIER KEEPS EVERYTHING BELOW IT</h3>
<table><thead><tr><th>Tier</th><th>Rarities</th><th>Acting it adds</th><th>Menu VFX (UI layer)</th><th>Pen VFX (WORLD)</th><th>Sounds</th></tr></thead><tbody>
<tr><td class="n">T1 Pals</td><td>Common, Uncommon</td><td>Life layer: breath (3.2 s), blinks every 2-5 s, eye darts, weight shifts, springy ears, tail and head. One family idle, notices you, a happy hop.</td><td>Uncommon: green sparkles on the hop.</td><td>Rarity disc (as built); Uncommon: green sparkles on the greeting.</td><td>PetGreet</td></tr>
<tr><td class="n">T2 Show-offs</td><td>Rare, Epic</td><td>+ Fidget set (shake, scratch, preen, stretch), follows the cursor, a timed trick with a wind-up.</td><td>Motes and a floor ring; Epic: a sheen across the card and a trail on the trick.</td><td>Motes (near only), a ring on the landing; Epic: a Trail on the trick.</td><td>+ Whirl</td></tr>
<tr><td class="n">T3 Legends</td><td>Legendary, Mythic</td><td>+ Eye contact before it acts; a signature trick: wind-up, rears out of the card, roar, landing, proud pose.</td><td>Legendary gold rays; Mythic pink motes orbiting in front and behind; rim glow on the outline; a 0.25 s card shake.</td><td>Wing-tip Trails on the leap, sparks, a landing ring; the neighbours flinch and look.</td><td>+ RevealLegendary / RevealMythic (short), BodyThud</td></tr>
<tr><td class="n">T4 Ascended</td><td>Sacred, Divine, Celestial, Eternal, Cosmic, Supreme</td><td>+ Hovers; the accessory acts as a second character (lags, flips, clinks); a blessing.</td><td>Sacred feathers and a light shaft, Divine sunburst, Celestial twinkles, Eternal afterimages, Cosmic planet orbit and nebula, Supreme crown and rainbow.</td><td>A blessing beam to a neighbour, a light shaft; the motif emitter near only.</td><td>+ RingChime, WakeChime</td></tr>
<tr><td class="n">T5 Secret</td><td>Secret</td><td>+ It knows it is watched: a locked stare and slow blinks; it taps the glass, blinks out and peeks back in. In the pen it keeps its distance, then plays a dome set piece.</td><td>A dark teal vignette, ripples and a crack on the glass.</td><td>A dark teal dome over the pen, afterimages.</td><td>+ RevealSecret (short)</td></tr>
</tbody></table></section>"""
LADDER = dict(
    file="v1-01-tier-ladder.html", name="Tier ladder: what each rarity tier adds", scene="ladder.js",
    cfg=dict(cols=[["fox", "Uncommon", 1], ["shark", "Epic", 2], ["dragon", "Mythic", 3], ["boar", "Sacred", 4], ["kitsune", "Secret", 5]],
             chips=[["LIFE LAYER", "breath + blinks", "eye darts, ears", "notice + hop", "Unc: sparkles"],
                    ["+ FIDGETS", "follows cursor", "timed trick", "motes + rings", "Epic: UI trail"],
                    ["+ SIGNATURE", "out of the card", "rays + motes", "rim glow", "card shake"],
                    ["+ HOVER", "accessory acts", "blessing", "light shaft", "motif VFX"],
                    ["+ AWARE", "locked stare", "taps the glass", "blinks out", "dark teal"]]),
    where="Overview: one stat card per tier (the same layers run in the pen)",
    subject="Subjects: the top rarity of each tier: Prism Fox (Uncommon), Galaxy Shark (Epic), Storm Dragon (Mythic), Hoplite Boar "
            "(Sacred), Void Kitsune (Secret). Each column plays its tier's signature in turn while the others keep their life layer.",
    code="Today: PetStyles gives each species an idle, up to 3 tricks (TRICK_GAP 8-18 s, TIER_RATE by rarity) and an aura; "
         "RevealStage covers the Rare to Secret reveals. Plan: one tier table (life layer, fidgets, timed trick, signature, "
         "accessory acting, awareness) that both the menu card and the pen read.",
    fix="Complexity climbs with rarity, so a rarer pet is visibly more alive and more spectacular: each tier keeps everything below "
        "it and adds one layer of acting and one layer of effects.",
    rig="Lids for blinks and sleep (all tiers; the one rig change). T3 and up, optional: Tail + TailTip and inner and outer wing "
        "segments for a richer roar and leap. The sleeping wing fold is a pose on the existing wing joint, not a new part.",
    now="Today rarity mostly changes the aura and how often a trick plays; the acting itself is the same rigid set for every tier, "
        "so a Secret moves like a Common.",
    plan="T1 Pals (Common, Uncommon): the life layer, one family idle, notice and a happy hop. T2 Show-offs (Rare, Epic): + fidgets, "
         "cursor tracking, a timed trick, motes and rings. T3 Legends (Legendary, Mythic): + a signature trick that breaks out of "
         "the card. T4 Ascended (Sacred to Supreme): + hover, the accessory as a second character, a blessing. T5 Secret: + it knows "
         "it is watched: a locked stare, it taps the glass, blinks out and peeks back in.",
    index="All five tiers side by side, each playing its signature in turn; table of what each tier adds",
    extra=LADDER_TABLE,
    beats=[
        beat("t1", "T1 Pals: notices you, happy hop, slow blink", 2.4, "Menu cards, one per tier; the other columns keep their life layer.",
             ["Ears perk, head snaps to the lens (look spring x2.3), breath holds.",
              "Hop 0.6 studs: crouch 0.82, air stretch 1.18, landing squash 0.82; tail wags 26 deg at 4.5 Hz.",
              "Slow blink: lids close, hold, open; head dips 5 deg with them."],
             "UI: Uncommon green sparkles at the top of the hop.", "PetGreet."),
        beat("t2", "T2 Show-offs: a fidget, then a trick", 2.4, "Menu cards.",
             ["Fidget: a wet-dog roll 14 deg at 8 Hz, decaying; ears and tail lag through their springs.",
              "Galaxy Shark: lunges 1.6 studs at the glass, the jaw snaps 34 deg twice, then a 360 deg barrel roll (four legs: a 360 deg spin hop)."],
             ["UI: Epic purple motes rise behind the pet; a floor ring at the end.",
              "Epic: a UI trail from the tail fin (Trails cannot render in a ViewportFrame)."],
             "Whirl (the roll); a chomp (new: search 'cartoon chomp')."),
        beat("t3", "T3 Legends: the signature trick", 2.8, "Menu cards.",
             ["Wind-up: squash 0.87, wings fold down 34 deg, head down 14 deg, chest down 8 deg, tail lashes 22 deg.",
              "Roar: rears, jaw 32 deg, wings up 24 deg, head up 26 deg, slides 1.1 studs out of the card toward the lens, trembles.",
              "Landing: squash 0.8, then a proud pose: chest out 8 deg, head up 10 deg and turned 28 deg, lids 0.28."],
             ["UI: rays behind the card speed up to 3.4x; a ring at the head on the roar; card shake on the roar and the landing; dust.",
              "3D: the outline copy turns the rarity colour and pulses (the rim glow: no bloom in a ViewportFrame)."],
             "RevealMythic (short cut) on the roar; BodyThud on the landing."),
        beat("t4", "T4 Ascended: rises, the halo acts, a blessing", 2.8, "Menu cards.",
             ["Rises from 0.05 to 0.24 of its height; legs dangle (front -8 deg, hind -16 deg, knees 22 and 18 deg), ears float.",
              "The halo lags the head on a spring, lifts 0.5 studs, flips 360 deg, spins up to 320 deg/s and clinks back on.",
              "Blessing: lids 0.9, head up 14 deg; it settles back down."],
             ["UI: a light shaft from the top of the card; sparkles at the halo on the clink; a ring and 7 feathers from the body (Sacred motif).",
              "The other T4 rarities swap the motif: Divine sunburst, Celestial twinkles, Eternal afterimages, Cosmic planet orbit, Supreme crown and rainbow."],
             "RingChime (the clink); WakeChime (the blessing)."),
        beat("t5", "T5 Secret: it knows you are there", 3.2, "Menu cards.",
             ["Locked stare: the head tracks the lens slowly (look speed 0.7), almost no micro-motion (unnaturally still).",
              "Slow blink.",
              "Steps 1.2 studs to the glass; a front paw rises 82 deg and taps twice (+16 deg each); head tilts 15 deg between the taps.",
              "Blinks out: narrows to 10 % width, stretches to 1.35 tall and fades; then peeks back in, tilted 20 deg."],
             "UI: teal ripples and a growing crack on the glass at each tap; a dark teal vignette on the card.",
             "Two glass taps (new: search 'tap on glass'); RevealSecret (short) on the blink-out."),
        beat("all", "All five, side by side", 2.0, "Menu cards.",
             ["Every column keeps its life layer (breath, blinks, eye darts) and looks at the lens, heads tilting 8 deg on slow offsets."],
             "UI: T3 and up keep faster rays; T2 to T4 keep their motes.", "none"),
    ])

# ---------------------------------------------------------------------------------------------- body families
FAM_TABLE = """<section class="panel extra"><h3>EACH VERB ON EACH FAMILY (COUNTS ARE OF THE 132 BUILT SCULPTS)</h3>
<table><thead><tr><th>Family</th><th>Breathe</th><th>Look</th><th>Move</th><th>Notice</th><th>Happy</th><th>Sleep</th></tr></thead><tbody>
<tr><td class="n">Four legs (46)</td><td>Chest swells; ears and tail follow</td><td>Head first, body follows 20 %</td><td>Walk or trot; gait from the distance covered</td><td>Ears first, head snaps</td><td>Hop, wag 26 deg at 4.5 Hz</td><td>Lies down, tail wraps, head turned</td></tr>
<tr><td class="n">Bird (24)</td><td>Body puffs</td><td>Quick head turns</td><td>Waddles, head bobs 6 deg at 2.2 Hz</td><td>Head snaps</td><td>Hop, flaps 40 deg at 10 Hz</td><td>Lies down, eyes shut</td></tr>
<tr><td class="n">Flyer with legs (9)</td><td>Wings rise and fall a little with the breath</td><td>Head first</td><td>Flies low: rises 0.18 of its height, flaps 40 deg at 4 Hz, legs dangle</td><td>Head snaps</td><td>Hop</td><td>Lies down, wings fold back 68 deg along the body</td></tr>
<tr><td class="n">Legless flyer (2)</td><td colspan="6">Uses the flyer verbs without legs: it always floats, and sleeps settled on the ground with its wings folded.</td></tr>
<tr><td class="n">Swimmer (18)</td><td>Fins ripple</td><td>Body turns with the head</td><td>Swims: tail beats 26 deg at 5 Hz</td><td>Turns to you</td><td>A 360 deg barrel roll, rising 0.5 studs</td><td>Sinks low, eyes shut</td></tr>
<tr><td class="n">Serpent (3)</td><td>Coils swell</td><td>Head first</td><td>An S-wave down the body</td><td>Head rises</td><td>Coils (squash 0.72), then springs up 0.6 studs</td><td>Lies flat, eyes shut</td></tr>
<tr><td class="n">Bug (14)</td><td>Abdomen pulses</td><td>Body turns</td><td>Scuttles</td><td>Head snaps</td><td>Jumps, knees out</td><td>Lies down, legs in</td></tr>
<tr><td class="n">Round (8)</td><td>Squash and stretch</td><td>Whole body leans</td><td>Hops along</td><td>Stretches tall 5 %</td><td>Two hops</td><td>Flattens 14 %</td></tr>
<tr><td class="n">Biped (7)</td><td>Chest rises</td><td>Head first</td><td>Walks</td><td>Head snaps</td><td>Hop with both arms up 150 deg</td><td>Sits, eyes shut</td></tr>
<tr><td class="n">Other (1)</td><td colspan="6">Uses the nearest family's verbs.</td></tr>
</tbody></table></section>"""
FAMILIES = dict(
    file="v1-05-species-families.html", name="Body families: the same verbs on eight skeletons", scene="families.js",
    cfg=dict(cells=[["fox", "FOUR LEGS", "46", "Uncommon"], ["chick", "BIRD", "24", "Common"], ["dragon", "FLYER WITH LEGS", "9", "Mythic"],
                    ["shark", "SWIMMER", "18", "Epic"], ["eel", "SERPENT", "3", "Secret", 70], ["spider", "BUG", "14", "Sacred"],
                    ["slime", "ROUND", "8", "Common"], ["golem", "BIPED", "7", "Legendary"]]),
    where="Menu card and pen (each verb plays the same way in both)",
    subject="One pet per body family. Counts are of the 132 built sculpts; the 2 legless flyers and 1 other use the nearest family.",
    code="Today: each built part carries a Motion attribute (Body, Head, Leg, Wing, Tail, Fin, Ear...) and PetStyles picks an idle "
         "per species. Plan: one verb set (breathe, look, move, notice, happy, sleep) with a branch per family, driven by the parts' "
         "Motion attributes, so all 132 pets get every verb without per-species code.",
    fix="The same six verbs play on every skeleton in the way that body would really do them, so no pet is left with a generic "
        "bob: birds bob their heads, serpents coil, round pets squash, flyers fold their wings to sleep.",
    rig="No new parts: each verb uses joints the family already has. Lids are the one addition (blinks and sleep). Optional: 105 "
        "sculpts have one-piece tails, so tails swing as one; a Tail + TailTip split would let them curl.",
    now="Today the families share a small set of idles and tricks, and no family blinks, sleeps or reacts to the player, so a shark, "
        "a spider and a slime all read as stiff.",
    plan="Breathe, look, move, notice, happy and sleep, each with a branch per family, as in the table under the board.",
    index="Fox, chick, dragon, shark, eel, spider, slime, golem: breathe, look, move, notice, happy, sleep",
    extra=FAM_TABLE,
    beats=[
        beat("breathe", "Breathe", 2.0, "Eight cells, one per family; the same camera in each.",
             ["Breath 3.2 s, deeper (x1.25) for the board: chest or body swells, ears, tails and fins follow through their springs; blinks and eye darts keep running."],
             "none", "none"),
        beat("look", "Look left, then right", 1.6, "Eight cells.",
             ["Head turns to a point 6 studs to the side, then the other side (look spring x1.4); the body follows 20 %; round pets lean the whole body."],
             "none", "none"),
        beat("move", "Move the family's way", 2.0, "Eight cells; each pet runs a small loop.",
             ["Legs: gait from the distance covered. Bird: head bob 6 deg at 2.2 Hz. Flyer: rises 0.18 of its height, flaps 40 deg at 4 Hz, legs dangle. "
              "Swimmer: tail beats 26 deg at 5 Hz. Serpent: an S-wave. Round: four hops a loop."],
             "WORLD (pen): dust at the foot plants of legged pets.", "soft steps and flaps (new)."),
        beat("notice", "Notice", 1.0, "Eight cells.",
             ["Ears perk first, then the head snaps to the lens (look spring x2.3); the breath holds; the body grows 5 %."],
             "WORLD (pen): a '!' over the head.", "PetGreet, pitched up."),
        beat("happy", "Happy", 1.2, "Eight cells.",
             ["Legged: a hop with a wag. Bird: hop and flap 40 deg at 10 Hz. Swimmer: a 360 deg barrel roll. Serpent: coils to 0.72, springs up 0.6 studs. "
              "Round: two hops. Biped: hop with both arms up 150 deg."],
             "UI or WORLD: the tier's sparkles (see the tier ladder).", "PetGreet."),
        beat("sleep", "Sleep", 2.0, "Eight cells.",
             ["Legged, birds, bugs, swimmers and serpents lie down; round pets flatten 14 %; bipeds sit. Lids close, breath slows to 5.2 s and "
              "deepens, head down 16 deg and turned 24 deg, tail down. Flyers fold their wings back 68 deg along the body."],
             "UI or WORLD: z's float up every 0.9 s.", "a soft sigh (new)."),
    ])

# ---------------------------------------------------------------------------------------------- performance
PERF_TABLE = """<section class="panel extra"><h3>LEVEL OF DETAIL: TODAY AND THE PLAN (PC / PHONE)</h3>
<table><thead><tr><th>Where the pet is</th><th>Today (PetVisualController.stepPens)</th><th>Plan</th></tr></thead><tbody>
<tr><td class="n">Near: inside 45 studs</td><td>The nearest 12 / 6 posed every frame, seen or not.</td><td>The nearest 8 / 4 <b>in view</b> get the full life layer at 60 Hz (springs, lids, eye darts, tricks); the next 4 / 2 get a cheap layer (breath, blinks, head look; no springs).</td></tr>
<tr><td class="n">Mid: 45 to 90</td><td>Share 154 / 77 part writes a frame, in turn.</td><td>Same share, in view only: breath and walk, no lids, no springs.</td></tr>
<tr><td class="n">Far: 90 to 160</td><td>Share 66 / 33 part writes a frame, in turn.</td><td>Body and legs only, in view only.</td></tr>
<tr><td class="n">Out of view</td><td>No view check: posed like the rest.</td><td>Frozen in its last pose; its walk still follows the server clock, so it is in the right place when it comes back into view.</td></tr>
<tr><td class="n">Beyond 160</td><td>Style asleep (aura off).</td><td>Same.</td></tr>
<tr><td class="n">Pets menu open</td><td>Pens keep posing behind the menu; the card spins.</td><td>Pens pause. Live viewports: 4 on PC (the card, the hovered tile, 2 tiles in turn for 3 s each), 2 on a phone (the card, the hovered tile); other tiles stay still pictures.</td></tr>
<tr><td class="n">Reduced Motion</td><td>No wandering: pets sit at home, calm motion.</td><td>Same, plus breath and blinks only: no tricks, no card shake, effects at 30 %.</td></tr>
</tbody></table>
<h3 style="margin-top:10px">COST BUDGET PER TIER (NEAR AND IN VIEW ONLY; EVERY NUMBER TO BE MEASURED)</h3>
<table><thead><tr><th>Tier</th><th>Extra math a frame</th><th>Effects</th><th>Caps</th></tr></thead><tbody>
<tr><td class="n">T1 Pals</td><td>Life layer: 4 springs (head, ears, tail), lids, eye darts.</td><td>Uncommon: one burst of 7 sparkles on a greeting.</td><td>Most pets are T1, so this layer sets the floor: the cheap layer beyond the nearest 8 / 4.</td></tr>
<tr><td class="n">T2 Show-offs</td><td>+ the trick's curves while it plays.</td><td>Motes: 1 emitter, rate 2 (near only); a ring part on landing; Epic: 1 Trail during the trick.</td><td>One trick per pet every 8-18 s (TRICK_GAP).</td></tr>
<tr><td class="n">T3 Legends</td><td>+ signature trick; the neighbours' flinch (a look only).</td><td>2 wing-tip Trails during the leap; up to 16 sparks; 1 landing ring.</td><td>At most 2 signature tricks across the hub at once; only in view.</td></tr>
<tr><td class="n">T4 Ascended</td><td>+ accessory spring, hover.</td><td>Motif emitter at rate 4 or less (near only); light shaft = 1 part; blessing = 1 Beam while the player is inside 45 studs.</td><td>1 blessing per pen at a time.</td></tr>
<tr><td class="n">T5 Secret</td><td>+ keep-away steering, afterimages (2 pooled ghost copies).</td><td>Dome set piece: local only, up to 20 particles.</td><td>1 dome across the hub at a time; once per visit.</td></tr>
</tbody></table>
<p>Global caps from the tech spec: 25 particles a burst, under 400 alive; client scripts at or under 2.0 ms a frame. Measure with <code>python tools/hub_cost.py 30</code> after <code>tools/pen_probe.py</code> fills the plots, PerfStats, and <code>tools/pets_perf.py</code>. The bars on the board are a model scaled to Day 10's measurement (1.3 ms for the pets, 1.5 ms client in all), not a measurement.</p></section>"""
PERF = dict(
    file="v1-06-performance.html", name="Performance: LOD near, far, off-screen and menus; the cost per tier", scene="perf.js",
    cfg=dict(budget=2.0, today=1.5, base=0.2, cp=1.3 / 460, menuW=104),
    controls={"today": {"type": "toggle", "label": "Dots show today's LOD (off: the plan)", "value": False}},
    where="Hub from above: 8 pens full (80 pets); the player walks from the spawn to pen 1",
    subject="Subject: the client's script time for pen pets. Today = Day 10's measurement; the plan = a model scaled to it, to be measured.",
    code="Today (PetVisualController.stepPens): PEN_NEAR 45 studs, the nearest PEN_NEAR_MAX 12 (6 on touch) posed every frame; the "
         "rest share PEN_PARTS 220 part writes a frame (110 on touch), 70 % to pets inside PEN_MID 90 and 30 % to those inside "
         "PEN_RANGE 160; beyond 160 the style sleeps. Distance only, no view check. Plan: the same rings plus a view check, a cap "
         "on full life, a cheap layer and a menu pause.",
    fix="Life costs math, so it goes where the player is looking: the nearest pets in view get the full life layer, the next few a "
        "cheap layer, pets behind the camera freeze, and an open menu pauses the pens so its live viewports get that time.",
    rig="No rig change. Lids add two part writes per pet with the full life layer; they are hidden at rest, so mid and far pets "
        "never write them.",
    now="Day 10: with all 8 pens full the pets take 1.3 ms of a 1.5 ms client frame on the Studio PC (the plan was 0.6 ms), against "
        "a 2.0 ms budget. The life layer adds math per pet, so it only fits if pets that cannot be seen stop costing anything.",
    plan="Near pets in view: full life, capped at 8 (4 on a phone); the next 4 (2): breath, blinks and a head look. Mid and far: as "
         "today, in view only. Out of view: frozen. Menu open: pens pause, 4 (2) live viewports. Reduced Motion: breath and blinks "
         "only. Tier effects run near and in view only, with the caps in the table.",
    index="Hub from above: LOD rings, view check, menu pause, Reduced Motion; cost model against the 2.0 ms budget; per-tier caps",
    extra=PERF_TABLE,
    beats=[
        beat("spawn", "At the spawn, facing the pad", 2.0, "Top-down hub; the camera is 12 studs behind the player.",
             ["Every pen is behind the camera. Today: the pens inside 160 studs are still posed. Plan: all frozen (out of view)."],
             "none", "none"),
        beat("turn", "Turns toward pen 1", 1.6, "Top-down.",
             ["The view sweeps across the pens; pets wake as the view reaches them (plan) and freeze as it leaves."],
             "none", "none"),
        beat("walk", "Walks to pen 1's gate", 2.4, "Top-down.",
             ["Inside 45 studs and in view: the nearest 8 get the full life layer, the next 4 the cheap layer; mid and far pets in view share the rest."],
             "WORLD: near T3 and up pets may play their tricks (ringed dots).", "none"),
        beat("menu", "Opens the Pets menu", 1.6, "Top-down, dimmed.",
             ["Pens pause. The menu's live viewports get the time: 4 on PC (card, hovered tile, 2 tiles in turn), 2 on a phone."],
             "UI only (see v1-02 and v1-03).", "none"),
        beat("reduced", "Reduced Motion on", 1.4, "Top-down.",
             ["Pets sit at home (as built); near pets keep breath and blinks only: no tricks, no springs, no card shake."],
             "Effects at 30 %.", "none"),
        beat("budget", "Looks around at the gate", 2.0, "Top-down.",
             ["The camera turns 14 deg each way: pets wake as they enter the view and freeze as they leave; the full-life cap holds at 8."],
             "none", "none"),
    ])

INDEX_FOOTER = "Status and next step: see STATUS.md in this folder."
BOARDS = [LADDER, MENU_T1, MENU_T2, MENU_T3, MENU_T4, MENU_T5, REACT, PEN_T1, PEN_T2, PEN_T3, PEN_T4, PEN_T5, FAMILIES, PERF]
