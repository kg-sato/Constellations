# After-fall storyboards v3: report (2026-12-20)

The owner on the v5 build: "It doesnt really make sense for a jar to be there, could it be something else? The animations
arent the best and the storyline is kind of hard to follow", and chose storm clouds. These boards replace the jars with
Aeolus' storm clouds and retell the sequence so that one cause drives every beat. Nothing in the game changed: these are
boards only (no `src/`, no Studio). Beat-by-beat detail (timing, caption, poses, sounds, what changes from v2, code
reused) is in `v3-index.md`; the generator is `tools/storyboard_v3.py`.

## Boards made

| File | Beat | Caption | Length |
|------|------|---------|--------|
| `v3-01-flying.html` | 1. Flying with three wild sky pets, the stamina runs out, thunder | Wild sky pets! | 2.0 s |
| `v3-02-storm-steals-pets.html` | 2. Aeolus rises, breathes in, his storm swallows the three pets into three little storm clouds | The storm stole 3 pets! | 3.0 s |
| `v3-03-knocked-down.html` | 3. He blows: the blast goes through his own clouds into the player; everyone falls; the grab misses | The wind knocks you down! | 2.4 s |
| `v3-04-clouds-land.html` | 4. Crash (v5's top-down kept), the clouds thud down one by one, dazed sit-up, a sound in the gold cloud | The storm clouds fell too! | 2.6 s |
| `v3-05-the-clue.html` | 5. A pet's silhouette in each cloud, lightning in its rarity colour, brighter under the hover | Lightning colour shows how rare! | 2.8 s |
| `v3-06-pick.html` | 6. The pick (v5's framing kept): stand, look at each hovered cloud, tap, point, walk over | Save one before / the wind takes them! | player's pace (30 s fuse) |
| `v3-07a-clear-common.html` | 7a. One swipe, the chick drops out, name, odds, size | Swipe the storm away! | 2.85 s |
| `v3-07b-clear-epic.html` | 7b. Swipe, backhand, hold, pop, the robin at chest height, facts | Swipe the storm away! | 4.35 s |
| `v3-07c-clear-legendary-fakeout.html` | 7c. Two swipes, the cloud swells and climbs gold to pink, stalls, settles gold, third swipe, gold pillar | Swipe the storm away! | 5.75 s |
| `v3-08-wind-takes-the-rest.html` | 8. The wind lifts the other two clouds, CALL THEM BACK! (R$19) beside them, gone or caught | The wind takes the other 2! | 2.8 s (+1.7 s if bought) |
| `v3-09-greet-summary.html` | 9. Hug, coins by the fist, distance on the arc, NEW BEST! above the head | You saved a pet! | 3.0 s |
| `v3-10-tailwind-home.html` | 10. Tailwind ribbon, crouch, launch, swirl wipe, land on the pad | The tailwind takes you home! | 2.2 s |
| `v3-11-repeat-landing.html` | 11. Landing 4 on: what skips (beats 1-5, the clear, greet, home) and what never does (pick, wind and offer, Legendary+) | (the pick's only) | illustrative |

The brief's "beat 6 three times" is the reveal, which v2 numbered 6. In the v3 story the pick is beat 6 and the clear
is beat 7, so the three reveals are 07a, 07b and 07c.

## What was weak in v5, frame by frame

From the phone 20:9 contact sheets `qa/canvas/1-rescue-loop/v5-*.jpg` (24 frames each), plus the notes of the helper
that built v5 (commit 9fce56f). Each board's "V5 IN GAME: WEAK FRAMES" panel repeats its part.

- **v5-01 (storm, gust).** 1-3: the capture opens on the hub grass with the HUD up, so the end of the run never shows.
  4-6: the player is a black blob beside Aeolus. 7-10: a static glare. 11-15: extreme face close-ups, the last a crop of
  eyes and nose under a grey overlay. 16-18: the gust is invisible (small sparkles only). 19-22: the jars never visibly
  fall. 23-24: the camera sits inside the wings. No pet is ever shown, so the jars have no reason (helper: nothing says
  why Aeolus blows the player down or that the jars hold pets; the gust is mostly close-ups of his face).
- **v5-02 (Icarus tumble).** 1-3: a held wide. 4: inside the wings. 5-6: a black blob. 7-9: a jar fills the frame.
  10-16: the grab does not read. 17-23: the camera inside the body. 24: the top-down works. Helper: wingsFail is an
  unreadable feather close-up; in flail and grabMiss the body fills the frame and a jar fills the lens.
- **v5-03 (crash).** One of the helper's strongest sheets; the octagon top-down and the impact dome (13-14) are kept.
  1-3: clipping. 4-8: a wing covers half the frame. 9-10: an empty site. 11-12: the drop reads as a horizontal slide.
  15-21: the player lies motionless on the diagonal while the jars land. 24: inside the body.
- **v5-04 (dazed).** Kept: the sit-up framing. 1-2: no reaction. 3: clipping. 4-6: a black crouched blob with a tiny
  face. 7-12: the head shake never shows. 13-15: a torso fills the frame. 16-18: the gaze is not visible. 19-24: at phone
  size the three jars look the same.
- **v5-05 (pick).** Kept: the arc framing. All 24 frames are one static wide, the player crouched with the back to the
  camera; only a faint pink glow from frame 15; the hover never reads.
- **v5-06a (Common uncork).** 3-6: huge black legs; the tug reads as kicking. 7-12: on the back with the legs up. 13: the
  name before the pet is visible. 16-18: "UNCOMM" cut off. 19-24: a static hold. Helper: gripCork and tug read as hugging
  or lunging; the body floats because its root stays at standing height; no pull-back.
- **v5-06b (Epic uncork).** 2-11: a crumpled body, the jar out of frame. 12-13: sky and a cork speck. 16-24: the robin's
  head cropped.
- **v5-06c (Legendary fake-out).** 2-11: an S-shaped blob between jars filling the frame. 11-12: the fake-out barely
  visible. 14-15: a confusing cut. 19-24: "LEGENDA" cut off. Helper: the fake-out is only a colour change.
- **v5-07 (whisk-away).** 3-7: the robin cropped. 3-12: the jars are never seen being whisked; 8-12 are mostly sky.
  13-18: the reach-up is good. 19: CALL THEM BACK! jumps to the top left, cropped. 24: clipping. Helper: a flower fills
  one frame of the low shot, the pets spiral mostly off screen, and why CALL THEM BACK appears is unclear.
- **v5-08 (greeting).** 3: clipping. 4-24: a crouch between the robin, which floats over the head (4-18), and the chick;
  the facts sit small at the left edge. Helper: the flying robin touches the top edge and the leftover containers clutter
  the frame.
- **v5-09 (tailwind).** 3-12: static. 13-15: the robin fills the frame. 16-19: plain white for about 0.6 s. No lift-off.
- **v5-10 (repeat landing).** The skip works (2-8), but 9-12 are a black blob, 17-18 are inside a wing and the chick, and
  19-21 put CALL THEM BACK! on a jar that never left.
- **Across all sheets.** The all-black tester avatar hides every pose (a builder follow-up: capture with a coloured QA
  avatar or a rim light); cameras sit too close (inside wings and bodies); long static holds; text cut off; pets cropped.

## How v3 answers them

- **Story.** Beat 1 shows the three pets flying free; beat 2 shows the storm swallowing them; beat 3's blast goes through
  Aeolus' own clouds, so they fall with the player; beat 4 lands them one by one in view. One caption per beat says it in
  plain words, and each UI fact still appears alone on its own beat (captions leave before the facts and the offer).
- **Animation.** Every shot carries timed pose keys with anticipation and follow-through (wind up, swipe, follow, settle;
  the crouch before the launch; the step back and the step in around the fake-out), the player's gaze per shot, and the
  camera rule from the v5 sheets (at least 9 studs, whole body and whole cloud in frame, head room over pets, no wing in
  the lens). New and remade BodyPose poses are written in BodyPose's degree format in `v3-index.md`; the swipe set keeps
  both feet planted (RootDrop), which fixes v5's floating body.
- **Colour.** The storm clouds and Aeolus' board cloud use `UITheme.Looks.slab` (Wall `#4F21A8`, Edge `#2A0C66`, Tray
  `#8C66E6`, Row `#D4BFFF`, Track `#35168A`) with a ZonesConfig sky rim `#78BEFF`; lightning and the backlit core use
  `PetsConfig.Rarities`; the storm darkens the sky with Edge purple; each section's sky is ZonesConfig's Sky and Fog. Board
  2's first shot shows the palette swatch (guide).

## Calls made

1. The pets are wild sky pets met in flight, not the player's own, so losing two is a missed chance and the R$19 offer
   never threatens something owned.
2. Aeolus' blast knocks his own clouds down with the player (he shakes his fist at it): one cause for the clouds at the crash.
3. The clear is a swipe: each swipe or tap is one hit, 1.5 s without input swipes by itself, a double tap clears at once
   (WindJars' DOUBLE). Swipes by rarity: Common and Uncommon 1, Rare 2, Epic 2 and a hold, Legendary 3 with the fake-out
   between 2 and 3, Mythic and up 3 and a hold. The wings beat with each swipe, so the player's own wind clears the storm.
4. No UNCORK button: one tap picks, the swipe is the action.
5. Clouds have no faces; the pet inside is the character.
6. Captions show on landings 1-3; from landing 4 only the pick's caption stays, because it is the instruction.
7. The wind is the pick's timer (the clouds lean harder over the 30 s fuse), as WindJars' Pressure did with hiss and rattle.
8. One new sound, CloudCrackle (pitch per tier), replaces JarRattle, CorkPop and CorkSqueak; everything else is in AudioConfig.
9. Timings start from v5's measured beats (`qa/save_beats/v5-beat-timing-pc_16x9.json`). With a Common reveal the first
   landing grows from about 17.7 s to about 23.7 s plus the pick (the flight, the theft and the clue are new, and each
   caption needs reading time); landing 4 on skips straight to the pick.
10. StormClouds.luau should keep WindJars' shape (New, Air, Bounce, Awake, OnHover, OnTap, OnDouble, ForceHover,
    Pressure, SetPicked, Hop, Strain, Show, Lift, Pop, Spout, Step, Clear, Destroy, Place); MouthAt becomes CoreAt, CorkAt
    goes, and it gains the silhouette and Dent from RescueCages. `v3-index.md` maps every function to its beat.
11. Recolouring Aeolus' 3D cloud in `tools/art/aeolus.py` to the slab purples is a builder step, not done here.

## Checks

- `python tools/storyboard_v3.py`: "wrote 13 v3 cards + v3-index.md to qa\canvas\10-motion-storyboards; checks passed
  (v1.check, pose keys, captions, CONTROLS)" and "smoke: 13/13 cards ran every beat without a script error" (node, the
  whole timeline and every shot at k = 0, 0.25, 0.5, 0.75, 1). The generator's own checks: every pose key names a pose the
  board can draw, faces are valid, keys run in order, one caption of at most 7 words per story board, every moving value
  has a start value.
- Independent parse of the written files: 13/13 start with `<!--CONTROLS`, the JSON loads, and the beat sliders match the
  shot count on every board.
- One visual look (headless Edge contact sheets, one frame per shot). Defects found and fixed before commit: the camera map
  hid the gold cloud in boards 3-6 and the rising clouds in board 8 (moved back to v2's top right, top left in board 8's
  rising shots); captions touched the flying or falling player's head in boards 1 and 3 (players lowered, captions at
  23 % height and kept left of the map); the clouds read as dark rings and the silhouettes overflowed (backlit rarity core,
  smaller silhouettes); the piglet's balloon string showed as a stick in its silhouette (clipped); the palette swatch was
  drawn under the letterbox (now over it); NEW BEST! overlapped the distance number (distance moved).
- Text checks: StormGust was first labelled new but already exists in AudioConfig (fixed); every pose the index names was
  checked against BodyPose.luau (board-only drawings such as hover, wave, peer, sigh, catchHug and land are mapped to real
  BodyPose poses); pose times were recomputed from the shot lengths.
- Canvas Studio: the 13 boards were copied to `tools\canvas-studio\data\inbox\`; the server took all 13 (moved to
  `inbox\added\` as pending cards).

## Limits and open questions

- Not checked: the boards at phone aspect (they are 16:9 storyboards; the build will need the usual phone check), the
  poses in the engine, and any sound. The board character is a 2D stand-in for the R15 avatar.
- With guides on, a second row of sound chips sometimes touches a caption's top edge; turning Guides off clears it.
- Questions for the owner: swipe or blow (the player blowing the cloud away, mirroring Aeolus)? Are wild pets OK? Hide
  captions after landing 3, or keep them? The honest colour makes the best cloud obvious at a glance: keep it, or show
  only silhouettes and light the colour under the hover alone?
