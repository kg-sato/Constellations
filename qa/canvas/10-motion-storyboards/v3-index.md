# After-fall storyboards v3: Aeolus' storm clouds (2026-12-20)

Owner on the v5 build: "It doesnt really make sense for a jar to be there, could it be something else? The animations
arent the best and the storyline is kind of hard to follow". The owner chose storm clouds. Story in one line: Aeolus' storm
steals three wild sky pets into little storm clouds, his gust knocks you down and the clouds fall too, you swipe one
cloud away to free its pet, and the wind takes the other two unless you call them back.

Nothing is built in the game until the owner OKs these boards. Play each card, retime any shot with its slider, switch
Section for the sky and the site, turn Guides off for a clean frame. Rebuild with `python tools/storyboard_v3.py`
(it reuses `tools/storyboard_v2.py` and `tools/storyboard_cards.py`). Report: `v3-report.md`.

| # | Board | Caption | Length v3 | v5 now |
|---|-------|---------|-----------|--------|
| 01 | `v3-01-flying.html` | Wild sky pets! | 2.0 s | not in v5 |
| 02 | `v3-02-storm-steals-pets.html` | The storm stole 3 pets! | 3.0 s | not in v5 (storm 0-1.45 s) |
| 03 | `v3-03-knocked-down.html` | The wind knocks you down! | 2.4 s | 1.45-4.4 s (jarsFall to bellyFlop) |
| 04 | `v3-04-clouds-land.html` | The storm clouds fell too! | 2.6 s | 4.4-7.2 s (bellyFlop to gaze) |
| 05 | `v3-05-the-clue.html` | Lightning colour shows how rare! | 2.8 s | inside 'gaze' 7.2-8.4 s |
| 06 | `v3-06-pick.html` | Save one before the wind takes them! | player's pace (example 3.3 s; 30 s fuse) | player's pace |
| 07a | `v3-07a-clear-common.html` | Swipe the storm away! | 2.85 s | 2.5 s |
| 07b | `v3-07b-clear-epic.html` | Swipe the storm away! | 4.35 s | 4.4 s |
| 07c | `v3-07c-clear-legendary-fakeout.html` | Swipe the storm away! | 5.75 s | 6.2 s |
| 08 | `v3-08-wind-takes-the-rest.html` | The wind takes the other 2! | 2.8 s (+1.7 s if bought) | 2.2 s |
| 09 | `v3-09-greet-summary.html` | You saved a pet! | 3.0 s | 3.0 s |
| 10 | `v3-10-tailwind-home.html` | The tailwind takes you home! | 2.2 s | 1.6 s |
| 11 | `v3-11-repeat-landing.html` | Save one before the wind takes them! | illustrative 6.9 s | as v2 |

## Beat by beat

### 1. Flying: wild sky pets, then the stamina runs out

- **Timing (2.00 s):** Out of stamina 0.50 s (0.00-0.50) · Sky pets fly with you 0.90 s (0.50-1.40) · Thunder! 0.60 s (1.40-2.00)
- **Caption:** "Wild sky pets!"
- **Key poses:** flight (reuse) 0.00 s, NEW sputter 0.25 s, flight at half wing strength (wings in hover) 0.50 s, greetHigh (reuse) as a wave 1.09 s, lookBackGust (reuse) 1.49 s. Gaze: forward, then to the pets (Neck yaw +35° to +50°), then back over the left shoulder (Neck yaw 72°).
- **Sound cues:** StaminaSputter (existing) · WingFlap (existing, weak, pitch 0.8) · PetGreet (existing) ×3, staggered and soft · WindLoop (existing, ducked) · StormGust (existing, a thunder roll) · WindLoop ducks
- **What changes from v2:** New beat. v2 started on Aeolus' gust; the pets only appeared inside jars after the crash.
- **Existing code reused:** FlightClient stall hand-over (v2), BodyPose flight and lookBackGust, CameraController.SetCutsceneShot, the existing pet models (PetStyles idles) for the three wild pets
- **Builder touches:** src/client/FlightClient.luau (stall hand-over), src/client/Pets/WakeReveal.luau (new first phase 'pets' before 'looms'), src/client/Pets/StormClouds.luau (NEW, WindJars' shape; the three pets fly free here, before the storm takes them), src/client/Flight/BodyPose.luau (NEW sputter), src/client/CameraController.luau (SetCutsceneShot)

### 2. The storm steals 3 pets

- **Timing (3.00 s):** Aeolus rises 0.80 s (0.00-0.80) · He breathes in 0.80 s (0.80-1.60) · The clouds swallow them 0.70 s (1.60-2.30) · Give them back! 0.70 s (2.30-3.00)
- **Caption:** "The storm stole 3 pets!"
- **Key poses:** flight (reuse) seen from behind, wings in hover, 0.00 s; NEW shield (pulled by the suction, forearms up) 1.08 s; NEW reachOut (flies after the clouds, face grit) 2.30 s. Gaze: on Aeolus, then on the gold cloud. Aeolus: Glare, then Puff (aeolus.py poses).
- **Sound cues:** StormGust (existing, thunder roll) · Aeolus 'Hrrmm' (optional voice) · BreathIn (existing, pitched down 0.6) · WindHiss (existing, rising) · NEW CloudCrackle ×3 (pitch up per tier) · PetGreet (existing, muffled squeak from inside) · WingFlapBig (existing) ×2 · the player's yell (optional voice)
- **What changes from v2:** New beat: the theft. v2 went straight from 'he looms' to the gust and gave his jars no reason; here the cause (pets taken) comes before the effect (you fall).
- **Existing code reused:** tools/art/aeolus.py poses Glare and Puff, RevealStage.Bolt (crackle), RescueCages' silhouette code (the pet model in black with a light rim) for the shapes inside the clouds, CameraController.SetCutsceneShot
- **Builder touches:** tools/art/aeolus.py (recolour his cloud to the slab purples), src/client/Pets/StormClouds.luau (NEW: New, Air(i, cf) holds each cloud on the theft path, Show(i, color, bright)), src/client/Pets/WakeReveal.luau (phases looms, suck, swallow, chase), src/client/Flight/BodyPose.luau (NEW reachOut, shield), RevealStage.Bolt (the first crackle)

### 3. The gust knocks you down, and the clouds fall too

- **Timing (2.40 s):** He puffs up 0.45 s (0.00-0.45) · BLOW 0.40 s (0.45-0.85) · Falling together 0.90 s (0.85-1.75) · Grab... miss! 0.65 s (1.75-2.40)
- **Caption:** "The wind knocks you down!"
- **Key poses:** NEW reachOut 0.00 s, gustHit (reuse) 0.55 s on contact, tumble (reuse) 0.85 to 1.75 s spinning 280°, flail (reuse) 1.75 s, grabMiss (reuse) 1.95 s, the zap 2.15 s, flail 2.27 s. Gaze: on Aeolus, then the clouds, then the hand reaching for the gold cloud.
- **Sound cues:** BreathIn (existing, pitched down 0.6) · StormGust (existing, the blast) · CloudHit (existing) on the body · FallWind (existing) · NEW CloudCrackle (tumbling) · NEW CloudCrackle (zap) · Heartbeat (existing, one beat)
- **What changes from v2:** v2's beats 1 and 2 (gust, Icarus tumble) become one: the jars rolling off his cloud become his clouds blown down with you; wingsFail (the feather close-up) is cut; the grab gets a side-on medium with the whole body and the whole cloud in frame.
- **Existing code reused:** BodyPose gustHit, tumble, flail, grabMiss; aeolus.py Puff, Blow, FistShake; WakeReveal's fall phase and hitstop; FallWind, StormGust, CloudHit
- **Builder touches:** src/client/Pets/WakeReveal.luau (phases puff, blow, fall, grab; no wingsFail close-up), src/client/Pets/StormClouds.luau (Air(i, cf) on the fall path), src/client/CameraController.luau (SetCutsceneShot: Distance at least 9 studs, whole body and whole cloud in frame), src/client/Flight/BodyPose.luau (gustHit, tumble, flail, grabMiss reused)

### 4. Crash, and the storm clouds land round you

- **Timing (2.60 s):** Crash 0.50 s (0.00-0.50) · Thud, thud, thud 0.80 s (0.50-1.30) · Sit up, dazed 0.70 s (1.30-2.00) · What's in there? 0.60 s (2.00-2.60)
- **Caption:** "The storm clouds fell too!"
- **Key poses:** belly (reuse) 0.30 s, lie + headUp at each thud 0.64 / 0.84 / 1.04 s (reuse, replaces crashSprawl), sitUp (reuse) 1.30 s, dazedShake (REMADE: three ±25° head shakes) 1.50 s, leanListen (reuse) 2.10 s. Gaze: dazed, then snaps to the gold cloud (Neck yaw 58°).
- **Sound cues:** LandingBoom + BodyThud (existing) · CloudShatter (existing) as a soft poof · CloudHit (existing, pitched down) ×3 + a short StormGust thunder pop each · WakeChime (existing, soft) · NEW CloudCrackle · PetGreet (existing, muffled, from inside)
- **What changes from v2:** v2's crash (belly-flop, jars thud down) and dazed beats merge into one board; jars become clouds that squash and hover instead of clinking; the player now reacts to each landing; the shake is three big head turns.
- **Existing code reused:** WakeSets hero site and the octagon top-down (v5), BodyPose belly, lie, headUp, sitUp, leanListen; LandingBoom, BodyThud, CloudShatter, CloudHit, WakeChime
- **Builder touches:** src/client/Pets/StormClouds.luau (Bounce(i): squash, one bounce, settle hovering 1 stud up; Place[i] round the pile), src/client/Pets/WakeReveal.luau (crash, thuds, wake), src/client/Pets/WakeSets.luau (hero site, kept), src/client/Flight/BodyPose.luau (belly, lie, headUp, sitUp, leanListen reused; dazedShake remade)

### 5. The clue: a pet inside each cloud, lightning in its rarity colour

- **Timing (2.80 s):** Pets inside 1.00 s (0.00-1.00) · Grey, purple, gold 1.00 s (1.00-2.00) · Hover: brighter 0.80 s (2.00-2.80)
- **Caption:** "Lightning colour shows how rare!"
- **Key poses:** sitUp to kneel (reuse) 0.00 to 0.40 s, kneel with the head turning to each flare (Neck yaw 30° / 45° / 60°) 1.00 to 2.00 s, kneel leaning in (Waist -20°) 2.32 s under the hover. Gaze: follows the dolly, then each flare, then the hovered cloud; the gold light on the face.
- **Sound cues:** NEW CloudCrackle ×3 (soft, panned) · NEW CloudCrackle, pitch 1.0 / 1.2 / 1.4 · NEW CloudCrackle (louder, pitch up)
- **What changes from v2:** v2's honest jar glow (cracks) becomes the clouds' lightning in the same PetsConfig colours, plus the pet's own silhouette inside; the clue gets its own board and caption instead of hiding in the dazed beat.
- **Existing code reused:** PetsConfig.Rarities colours (UITheme.Rarity), RescueCages' silhouette (black model, light rim), RevealStage.Bolt for the crackle, WindJars' hover (OnHover, ForceHover) and Hop
- **Builder touches:** src/client/Pets/StormClouds.luau (Show(i, color, bright): the rarity crackle, 0.25 at rest, 1 under the hover; the silhouette from RescueCages; OnHover; Hop), src/server/Systems/PetGachaServer.luau (OfferLanding still sends each slot's tier, unchanged from v2), src/client/Flight/BodyPose.luau (kneel reused, peer)

### 6. Pick one cloud (the player's pace)

- **Timing (3.30 s):** Up on your feet 0.60 s (0.00-0.60) · Which one? 1.40 s (0.60-2.00) · Tap! 0.50 s (2.00-2.50) · To the cloud 0.80 s (2.50-3.30)
- **Caption:** "Save one before the wind takes them!"
- **Key poses:** kneel to stand (reuse) 0.09 to 0.36 s after a 0.09 s dip, stand with the head following the hover (Neck yaw -20° / 0° / +30°) 0.60 to 2.00 s, NEW point 2.13 s, stand with two steps to the cloud 2.50 to 3.30 s. Gaze: each hovered cloud, then the picked one.
- **Sound cues:** WindHiss (existing, rising) · NEW CloudCrackle per hover · WindHiss · UIClick (existing) · NEW CloudCrackle (bright) · footsteps (existing walk)
- **What changes from v2:** v2's two-step pick (tap the jar, then a big UNCORK button) becomes one tap: the clear (beat 7) is the action. Hiss and rattle become the wind straining the clouds. The caption replaces the PICK ONE JAR! title.
- **Existing code reused:** WindJars' pick logic as is (Awake, OnHover, OnTap, OnDouble, ForceHover, Pressure, SetPicked, Hop), RescueUI's fuse, PetGachaServer ChooseRescue, UIClick
- **Builder touches:** src/client/Pets/StormClouds.luau (Awake(true), OnHover, OnTap picks, OnDouble clears at once (DOUBLE 0.38 s, as WindJars), Pressure(p) over the fuse: the clouds lean and strain in the coming wind, 15 s the wind hisses, 25 s they hop; SetPicked; Hop), src/client/UI/RescueUI.luau (no UNCORK button: the swipe is the action), src/server/Systems/PetGachaServer.luau (ChooseRescue and the 30 s fuse unchanged)

### 7a. Swipe it away: Common (one swipe)

- **Timing (2.85 s):** Wind up 0.45 s (0.00-0.45) · SWIPE: it bursts 0.30 s (0.45-0.75) · Freed! 0.60 s (0.75-1.35) · Name 0.50 s (1.35-1.85) · Odds 0.50 s (1.85-2.35) · Size 0.50 s (2.35-2.85)
- **Caption:** "Swipe the storm away!"
- **Key poses:** stand 0.00 s, NEW swipeReady 0.27 s (anticipation), NEW swipe 0.54 s (contact), NEW swipeFollow 0.75 s, stand + happy 0.99 s (settle), stand / head tilt for the facts 1.35 to 2.85 s. RootDrop keeps both feet on the ground through every swipe (fixes the floating body).
- **Sound cues:** WingFlap (existing, the wings rising) · WingFlapBig + Whirl (existing) · CloudShatter (existing) on the burst · RevealPop (existing, small) · PetGreet (existing) cheep · BannerDrop (existing) · TimingTick (existing) per tick · BannerSlam (existing) on the last · UIClick (existing)
- **What changes from v2:** v2's tug, tug, pop (pTug, recoil, cork, wind spout) becomes wind up, swipe, burst; the pet comes out of the cloud where it sat; the facts are v2's, placed so no word is cut (the tag sizes to its text).
- **Existing code reused:** RevealUI name / 1 in N / size beats and timings, v2's fact layout, CloudShatter, RevealPop, BannerDrop, TimingTick, BannerSlam, UIClick; WindJars' Strain and Pop shape
- **Builder touches:** src/client/Pets/StormClouds.luau (Strain(i, k), Pop(i, 1) bursts the cloud, Spout(i, true) the small puff that sets the pet down; swipe input: every swipe or tap is one hit, 1.5 s without input swipes by itself), src/client/Pets/WakeReveal.luau (the clear replaces the uncork), src/client/UI/RevealUI.luau (name, odds, size: unchanged), src/client/Flight/BodyPose.luau (NEW swipeReady, swipe, swipeFollow)

### 7b. Swipe it away: Epic (two swipes and a hold)

- **Timing (4.35 s):** Wind up 0.45 s (0.00-0.45) · Swipe 1: it holds 0.45 s (0.45-0.90) · Swipe 2: backhand 0.45 s (0.90-1.35) · Hold! 0.60 s (1.35-1.95) · POP 0.40 s (1.95-2.35) · Freed! 0.50 s (2.35-2.85) · Name 0.50 s (2.85-3.35) · Odds 0.50 s (3.35-3.85) · Size 0.50 s (3.85-4.35)
- **Caption:** "Swipe the storm away!"
- **Key poses:** NEW swipeReady 0.27 s, NEW swipe 0.59 s, NEW swipeFollow 0.90 s, NEW swipeBack 1.04 s, NEW push (hold) 1.53 to 1.95 s, stand + awe 2.07 s (blown back half a step), stand for the facts 2.85 to 4.35 s. Gaze: on the cloud, then up after the robin, then on the robin at chest height.
- **Sound cues:** WingFlap (existing, the wings rising) · WingFlapBig + Whirl (existing) · CloudHit (existing) · Charge (existing, rising) · NEW CloudCrackle (loud) · CloudShatter + RevealPop (existing) · PetGreet (existing) chirp · BannerDrop (existing) · TimingTick (existing) per tick · BannerSlam (existing) on the last · UIClick (existing)
- **What changes from v2:** v2's tug ×2, hold, pop becomes swipe, backhand, hold, pop with the same rhythm and v5's measured beat times kept close (tug2 0.5, hold 1.1, pop 1.7 there; swipe 0.59, backhand 1.04, hold 1.35, pop 1.95 here).
- **Existing code reused:** RevealStage.Pulse and Tint (the purple light), RevealUI, RevealPop, BannerSlam; v2's Epic fact timings
- **Builder touches:** src/client/Pets/StormClouds.luau (Strain grows per hit, Pressure-style hold: the finger stays down and the wings keep beating, Pop(i, 2)), src/client/Pets/WakeReveal.luau, src/client/UI/RevealUI.luau, src/client/Flight/BodyPose.luau (NEW swipeBack, push)

### 7c. Swipe it away: Legendary with a fake-out (three swipes)

- **Timing (5.75 s):** Wind up 0.45 s (0.00-0.45) · Swipe 1 0.45 s (0.45-0.90) · Swipe 2: it swells 0.45 s (0.90-1.35) · It climbs 0.70 s (1.35-2.05) · Stall 0.50 s (2.05-2.55) · Settles on gold 0.45 s (2.55-3.00) · Final swipe: gold pillar 0.45 s (3.00-3.45) · Freed! 0.70 s (3.45-4.15) · Name 0.50 s (4.15-4.65) · Odds 0.60 s (4.65-5.25) · Size 0.50 s (5.25-5.75)
- **Caption:** "Swipe the storm away!"
- **Key poses:** NEW swipeReady 0.27 s, NEW swipe 0.59 s, NEW swipeBack 1.04 s, NEW shield 1.24 to 2.30 s (a step back, forearms up), squint and lean in 2.30 s, swipeReady 2.82 s (steps back in), NEW swipe 3.14 s, swipeFollow 3.45 s, gasp (reuse) 3.66 s, stand for the facts 4.15 to 5.75 s. Gaze: on the cloud the whole time, up with the rise, down with the drop, down with the piglet.
- **Sound cues:** WingFlap (existing, the wings rising) · WingFlapBig + Whirl (existing) · CloudHit (existing) · WingFlapBig (existing) · NEW CloudCrackle (a roar building) · NEW CloudCrackle (pitch climbing) · Charge (existing) · NEW CloudCrackle (sputtering) · CloudHit (existing, heavy) · NEW CloudCrackle (back to gold) · RevealLegendary (existing) · PetGreet (existing) oink · BannerDrop (existing) · TimingTick (existing) per tick · BannerSlam (existing) on the last · UIClick (existing)
- **What changes from v2:** v2's fake-out was a colour change in the jar's cracks; here the cloud acts (swells, rises, sinks with a thump) and the player acts (pushed back, shields, leans in, steps back in). Never a false final: it always settles on the true tier before the burst.
- **Existing code reused:** WakeReveal's fake-out rule and phases (climb, stall, settle), RevealStage.GoldPillar / GoldRays / Shockwave, RevealLegendary, the Legendary-and-up never-cut-short rule
- **Builder touches:** src/client/Pets/StormClouds.luau (Show(i, color) climbs gold to Mythic pink and back, Lift(i, studs) the swell and rise, Strain, Pop(i, 3) into RevealStage.GoldPillar), src/client/Pets/WakeReveal.luau (fake-out phases climb, stall, settle as v5), src/client/Pets/RevealStage.luau (GoldPillar, GoldRays, Shockwave), src/client/Flight/BodyPose.luau (NEW shield)

### 8. The wind takes the other two (CALL THEM BACK, R$19)

- **Timing (4.50 s):** The wind comes back 0.50 s (0.00-0.50) · Up and away 0.90 s (0.50-1.40) · CALL THEM BACK! 0.80 s (1.40-2.20) · Gone (not bought) 0.60 s (2.20-2.80) · (If bought) caught! 1.70 s (2.80-4.50)
- **Caption:** "The wind takes the other 2!"
- **Key poses:** stand with a head turn to the clouds (Neck yaw 40°) 0.00 s, reachUp (reuse) 0.86 s, reachUp eases down to stand (a sigh) 2.47 s, then a smile at the piglet (Neck yaw -40°) 2.65 s; bought: hugClose (reuse) catching both 3.82 s. Gaze: the clouds all the way up, then the new pet.
- **Sound cues:** WindHiss (existing) · Whirl (existing) · WindHiss (rising) · Notify (existing) · BannerDrop (existing) · Purchase (existing) · Fanfare (existing) · CloudShatter ×2
- **What changes from v2:** v2's jars burst and their pets rode the winds away (off screen); here the closed clouds rise slowly and stay in frame, so the offer has something to point at. The button is beside the clouds, not on a jar.
- **Existing code reused:** RescueUI's CALL THEM BACK! button, its R$19 price (ShopConfig SaveAllThree), the CALL BACK dock and the 20 s window, the Always Save All pass rule, Purchase, Fanfare, BodyPose reachUp
- **Builder touches:** src/client/Pets/StormClouds.luau (Air(i, cf) on a rising path that stays in frame, then off the top right; Pop when called back), src/client/UI/RescueUI.luau (CALL THEM BACK! beside the departing clouds with a pointer to them, R$19 = ShopConfig SaveAllThree; docks to the CALL BACK pill for the server's 20 s window; none on the tutorial landing; the Always Save All pass skips it and plays the catch), src/server/Systems/PetGachaServer.luau (unchanged)

### 9. Greet the pet, then the run's summary

- **Timing (3.00 s):** Hello! 0.90 s (0.00-0.90) · Coins 0.60 s (0.90-1.50) · Distance 0.60 s (1.50-2.10) · New best! 0.60 s (2.10-2.70) · Ready 0.30 s (2.70-3.00)
- **Caption:** "You saved a pet!"
- **Key poses:** hugLow (reuse) 0.36 s, the hug as the pet arrives 0.54 s (hugClose, reuse), fistPump (reuse) 1.08 s, stand looking up (Neck +35°) 1.50 s, cheer (reuse) with a hop 2.22 s, stand smiling at the camera 2.70 s. Gaze: the pet, the fist, the arc, the camera.
- **Sound cues:** PetGreet (existing) · LandingChime (existing) · CoinGain (existing) ticks · TimingTick (existing) ticks · BannerSlam (existing) · Fanfare (existing, short)
- **What changes from v2:** v2's greet-summary kept its facts in a row at the left; here coins sit by the fist, the distance along the arc, NEW BEST! above the head. The leftover jars are gone (the wind took them in beat 8).
- **Existing code reused:** BodyPose greetLow, hugLow, hugClose, fistPump, cheer; the run summary's numbers (money, distance, best) and their v5 timings (money 1.2, distance 1.8, best 2.47 there; 1.05, 1.68, 2.19 here); CoinGain, LandingChime, Fanfare
- **Builder touches:** src/client/Pets/WakeReveal.luau (greet: no containers left to clean up; the camera frames the pet with head room), src/client/UI/RevealUI.luau / the run summary (each fact by what it describes), src/client/Flight/BodyPose.luau (greetLow, hugLow, hugClose, fistPump, cheer reused)

### 10. The tailwind carries you and your pet home

- **Timing (2.20 s):** The tailwind 0.60 s (0.00-0.60) · Crouch, launch 0.50 s (0.60-1.10) · Whoosh 0.50 s (1.10-1.60) · Home 0.60 s (1.60-2.20)
- **Caption:** "The tailwind takes you home!"
- **Key poses:** stand 0.00 s, crouchPad (reuse, the anticipation dip) 0.75 s, flight (reuse) 0.85 s launching with the legs trailing (follow-through), flight 1.10 to 1.60 s, crouch (reuse) landing on the pad 1.84 s, stand 2.08 s. Gaze: up the ribbon, then home.
- **Sound cues:** Whirl (existing, warm) · WindLoop (existing) · WingFlapBig (existing) · LaunchWhoosh (existing) · Whirl (existing, peak) · LandingChime (existing)
- **What changes from v2:** v2's tailwind plan kept; the lift-off gets a crouch and a launch, the pet flies along, the wipe swirls instead of fading to white.
- **Existing code reused:** CutsceneClient's wind wipe, BodyPose crouchPad / flight / land, the hub launch pad, Whirl, LandingChime
- **Builder touches:** src/client/Pets/WakeReveal.luau (home phase: a real lift-off before the wipe; the wipe never shows plain white longer than 0.15 s), src/client/CutsceneClient.luau (wind wipe), src/client/Flight/BodyPose.luau (crouchPad, flight, land reused)

### 11. Repeat landings: what can be skipped (the pick and the wind never skip)

- **Timing (6.90 s):** Landings 1 to 3: full 1.00 s (0.00-1.00) · Landing 4 on: skip sign 0.80 s (1.00-1.80) · Skip in beats 1 to 5 0.80 s (1.80-2.60) · The pick: never skips 1.00 s (2.60-3.60) · Clear: skip to the reveal's end 0.90 s (3.60-4.50) · The wind always plays 1.40 s (4.50-5.90) · Legendary and up: never cut short 1.00 s (5.90-6.90)
- **Caption:** "Save one before the wind takes them!"
- **Key poses:** As each board.
- **Sound cues:** Whirl (existing) · Whirl (existing, short) · LandingChime (existing)
- **What changes from v2:** v2's skip rules, moved onto the v3 beats: 'beats 1-4' becomes 'beats 1-5' (the clue is skippable), the uncork becomes the clear, and the whisk-away with its offer is locked on the strip.
- **Existing code reused:** CutsceneClient's skip sign, WakeReveal's jumps (to the pick, to the reveal's end, to home), the saved Landings count
- **Builder touches:** src/server/Systems/PetGachaServer.luau (the saved Landings count, as v2), src/client/CutsceneClient.luau (skip sign and rules), src/client/Pets/WakeReveal.luau (jump to the pick, to the reveal's end, to home; captions only on landings 1-3 except the pick's)

## Poses for BodyPose.luau (degrees, BodyPose's format)

- **sputter:** NEW · Waist V(-10) · Neck V(-18) (head drops) · LArm V(-10, 0, -25), RArm V(-10, 0, 25) (arms sag) · Elbows 15 · LLeg V(10, 0, -5), RLeg V(14, 0, 5), Knees -25 · FlightAdd at 0.3 strength
- **reachOut:** NEW · Waist V(12, -15) · Neck V(20, -20) (eyes up on the clouds) · RArm V(150, 0, 25), RElbow 5 (hand open) · LArm V(40, 0, -35), LElbow 30 · LLeg V(-20, 0, -8), RLeg V(-35, 0, 8) (legs trail) · LKnee -40, RKnee -20
- **swipeReady:** NEW (anticipation) · RootDrop 0.3 (knees bent, feet planted) · Waist V(-6, -40) (twist away from the cloud) · Neck V(-5, 35) (eyes stay on it) · LArm V(150, 0, -55), RArm V(140, 0, -20) (both hands high on the far side) · LElbow 25, RElbow 35 · LLeg V(-12, 0, -16), RLeg V(18, 0, 14) · LKnee -30, RKnee -45 · wings Flare
- **swipe:** NEW (contact) · RootDrop 0.35 · Waist V(-18, 35) (twists through) · Neck V(-15, -10) · LArm V(60, 0, 40) (across the chest) · RArm V(45, 0, 70) · Elbows 5-10 · LLeg V(-20, 0, -14), RLeg V(35, 0, 10) (weight onto the front foot) · LKnee -20, RKnee -55 · one forward wing beat (FlightAdd 1.4, once)
- **swipeFollow:** NEW (follow-through, 0.2 s, then settles to stand in 0.25 s) · RootDrop 0.2 · Waist V(-8, 55) · Neck V(0, -20) · LArm V(95, 0, 70), RArm V(110, 0, 80), Elbows 20 · LLeg V(-25, 0, -12), RLeg V(28, 0, 12)
- **swipeBack:** NEW (backhand) · the mirror of swipe: Waist V(-16, -45) · LArm V(55, 0, -75), RArm V(50, 0, -40) · LLeg V(30, 0, -10), RLeg V(-20, 0, 12)
- **push:** NEW (hold) · RootDrop 0.3 · Waist V(-20, 10) · LArm V(85, 0, -10), RArm V(85, 0, 10) (both arms straight into the cloud), Elbows 10 · LLeg V(-30, 0, -10) (back leg braced), RLeg V(30, 0, 8), RKnee -50 · wings beat fast
- **shield:** NEW (the fake-out swell) · Root V(10) (leans back), RootDrop 0.25 · Waist V(8) · Neck V(-15, 0, 8) · LArm V(110, 0, -20), RArm V(110, 0, 20), Elbows 120 (forearms in front of the face) · LLeg V(-25, 0, -12) (a step back), Knees -35 / -20
- **point:** NEW · Waist V(4, 20) · Neck V(-6, 25) · RArm V(80, 0, 35), RElbow 0 (points at the cloud) · LArm V(5, 0, -8)
- **dazedShake:** REMADE · body as today, plus Neck yaw ±25° three times over 0.6 s (WakeReveal.Step) and LArm V(150, 0, -30), LElbow 120 (a hand rubs the head); today's shake does not show (v5-04 frames 7-12)
- **headUp:** REUSED in place of crashSprawl · lie on the pile, then headUp (Neck -30°) at each cloud's thud and back down in 0.15 s; crashSprawl's diagonal read as a still black shape for 7 frames (v5-03 15-21)

Reused as they are (they read once the camera keeps its distance and the avatar has colour): flight, lookBackGust,
gustHit, tumble, flail, grabMiss, belly, lie, headUp, sitUp, leanListen, kneel, stand, crouchPad, reachUp, hugLow, hugClose,
greetLow, greetHigh, fistPump, cheer, gasp, crouch. Board-only drawings with no BodyPose of their own: hover, wave, peer, sigh, catchHug, land (each board names the BodyPose to use). Retired with the jars: gripCork, tug, recoil (read as hugging, lunging or falling
over in v5-06a frames 3-12 and v5-06b 2-11), crashSprawl (v5-03 15-21).

## StormClouds.luau: WindJars' shape, cloud by cloud

New(set, slots, places, calm, sfx) and Place / Tall / Mid as WindJars. Air(i, cf?) the theft path, the fall and the
wind's path (beats 2, 3, 8). Bounce(i) the landing's squash (4). Awake, OnHover, OnTap, OnDouble, ForceHover the pick (5, 6).
Pressure(p) the wind leaning on them over the fuse (6). SetPicked, Hop (5, 6). Strain(i, k) the shake under the swipes
and the hold (7). Show(i, color, bright) the rarity lightning, also the fake-out's climb (5, 7c). Lift(i, studs) the
fake-out's rise (7c). Pop(i, power) the burst: 1 puff, 2 purple burst, 3 into RevealStage.GoldPillar (7). Spout(i, on)
the small puff that sets the pet down (7). MouthAt(i) becomes CoreAt(i) (where the pet sits, for the camera); CorkAt goes.
Step, Clear, Destroy as WindJars. New: the silhouette inside (RescueCages' black model with a light rim) and Dent(i, dir)
(RescueCages had one) for each swipe's hit.

## Calls made

1. Numbering: the brief's 'beat 6 three times' is the reveal (v2 numbered the uncork 6). In v3's story the pick is 6 and the clear is 7, so the three reveals are 07a (Common), 07b (Epic) and 07c (Legendary with the fake-out).
2. The pets are wild sky pets, never the player's own: beat 1 shows them flying free, so losing two to the wind is a missed chance, not a loss, and the R$19 offer never threatens something the player owns.
3. Why the clouds fall with you: Aeolus' blast goes through his own three clouds on its way to the player (beat 3), and he shakes his fist at the mistake. One cause for the theft, the fall and the clouds at the crash.
4. The clear is a swipe (each swipe or tap is one hit; 1.5 s without input swipes by itself, a double tap clears at once, as WindJars' DOUBLE). Swipes by rarity: Common and Uncommon 1, Rare 2, Epic 2 and a hold, Legendary 3 with the fake-out, Mythic and up 3 and a hold. The player's wings beat with every swipe, so your own wind blows Aeolus' storm away.
5. No UNCORK button: one tap picks, the swipe is the action. The pick keeps v5's framing (the helper's strongest sheet) and adds the acting.
6. Clouds have no faces: they are pieces of Aeolus' storm, not characters; the pet inside is the character.
7. Colours: storm clouds and Aeolus' board cloud use UITheme.Looks.slab (Wall #4F21A8 body, Edge #2A0C66 underside and outline, Tray #8C66E6 tops, Row #D4BFFF highlights, Track #35168A in the hollow) with a ZonesConfig sky-blue rim (#78BEFF); lightning uses PetsConfig.Rarities colours; the storm darkens the sky with Edge purple; each section's sky is ZonesConfig's Sky and Fog. Recolouring the 3D cloud in tools/art/aeolus.py is a builder step (not done here).
8. Captions: one per story beat, a slab-purple ribbon at the top centre (the bottom holds the ground, the clouds and the pick's tap targets). They show on landings 1-3; from landing 4 only the pick's caption stays, because it is the instruction.
9. The wind is the pick's timer (no countdown number): the clouds lean harder as the 30 s fuse runs (15 s the wind hisses, 25 s they hop), as WindJars' Pressure did with hiss and rattle.
10. One new sound, CloudCrackle (pitch per tier), replaces JarRattle, CorkPop and CorkSqueak; everything else reuses AudioConfig sounds.
11. Timings start from v5's measured beats (qa/save_beats/v5-beat-timing-pc_16x9.json). With a Common reveal the first landing grows from about 17.7 s plus the pick to about 23.7 s plus the pick (the flight, the theft and the clue are new beats, and each caption needs about 1.5 s to read); from landing 4 a skip jumps to the pick.
12. Camera rule for the builder, from the v5 sheets: never closer than 9 studs to the player or a cloud, the whole body and the whole cloud in frame, at least 10 % head room over any pet, no wing between the lens and the subject.

## Questions for the owner

1. Swipe or blow? The boards use a swipe (the arms and a wing beat). The other option: the player blows the cloud away, mirroring Aeolus.
2. Wild pets: OK that the three pets are wild sky pets met in flight (not pets the player already owns)?
3. Captions after landing 3: hide them (boards) or keep them on every landing?
4. Hover in the clue: the honest colour makes the best cloud obvious; keep the colour clue as is (the pick is then mostly 'which pet do I want'), or show only the silhouettes and light up the colour under the hover alone?
