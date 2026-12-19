# After-fall remake storyboards (v2, plan 2026-12-19)

Aeolus' wind jars: everything from the moment flight ends until the player is home. The owner's review gate: nothing
is built in the game until these boards are OK. Play each card, retime any shot with its slider, switch Section to
see the crash site's dressing per section, turn Guides off for a clean frame, and mark Needs edit on any beat.

Plan: `C:\Users\kgsat\.claude\plans\pure-doodling-codd-of-4e2deacc-cc07-47f9-87bf-d256e2344c67.md`. Rebuild the cards with
`python tools/storyboard_v2.py` (it reuses the v1 engine in `tools/storyboard_cards.py`).

| # | Board | Beat | What happens | Length | Plan step that builds it |
|---|-------|------|--------------|--------|--------------------------|
| 01 | `v2-01-storm-gust.html` | 1. Storm gust: Aeolus blows you out of his sky | Stamina runs out, He looms, Cheeks puff, BLOW, His jars fall | 2.2 s | 2 art (aeolus.py, wind_jar.py), 4 client (FlightClient stall hands over; BodyPose lookBackGust, tumble), 5 sound |
| 02 | `v2-02-icarus-tumble.html` | 2. Icarus tumble: the wings give out | Wings fail, Spin and flail, Grab... miss!, The site rushes up | 2.5 s | 4 client (WakeReveal fall phase, CameraController Drive shots; BodyPose tumble, flail, grabMiss), 2 art (wind_jar.py), 5 sound |
| 03 | `v2-03-crash.html` | 3. Crash: belly-flop into the soft cover | Belly-flop, Impact, Jar 1 lands, Jar 2 lands, Jar 3 lands | 1.5 s | 2 art (crash_site.py with the per-zone dressing table), 4 client (WakeSets hero site at WorldConfig.WakeSpot; BodyPose crashSprawl), 5 sound |
| 04 | `v2-04-dazed-discover.html` | 4. Dazed, then discovering the jars | Sit up, shake it off, What was that?, Follow the gaze | 2.5 s | 4 client (WakeReveal; BodyPose dazedShake, leanListen), 5 sound (JarRattle, WindHiss) |
| 05 | `v2-05-pick.html` | 5. Pick: read the glow, uncork one jar | The pick shot, Hover: left jar, Hover: middle jar, Hover: right jar, Pressure rises (the timer), Tap: pick it, UNCORK! | player's pace (example 6.7 s; 30 s fuse) | 3 server (OfferLanding sends each slot's tier; saved Landings count), 4 client (WindJars.luau glow and pressure; RescueUI UNCORK; BodyPose peer, gripCork), 5 sound |
| 06a | `v2-06a-uncork-common.html` | 6a. Uncork reveal: Common (quick) | Tug, tug, Pop!, Wind spout, Name, 1 in 5, Size | 2.5 s | 4 client (WindJars uncork; WakeReveal reveal phase; RevealUI facts; BodyPose tug, recoil), 5 sound (CorkPop) |
| 06b | `v2-06b-uncork-epic.html` | 6b. Uncork reveal: Epic (holds longer) | First tug, Second tug, Hold..., POP!, Spout, Name, 1 in 87, Size | 4.4 s | 4 client (WindJars uncork; WakeReveal; RevealStage Tint, Pulse, Shockwave; RevealUI facts), 5 sound |
| 06c | `v2-06c-uncork-legendary-fakeout.html` | 6c. Uncork reveal: Legendary with a fake-out | Gold spills, Second tug, Fake-out: it climbs, Stall..., Settles: gold, POP + gold pillar, Spout, Name, 1 in 1,000, Size | 6.2 s | 4 client (WindJars glow fake-out; RevealStage GoldPillar, GodRays; RevealUI facts; BodyPose reactions), 5 sound |
| 07 | `v2-07-whisk-away.html` | 7. The others whisk away (Save All / Call Back by the hand) | Corks blow, Swept up, Reach: CALL THEM BACK, Gone, IF PAID: cork the wind, IF PAID: caught | 2.5 s (+1.7 s if paid) | 4 client (WindJars whisk-away and call-back catch; RescueUI Save All by the hand), 3 server (Save All, Call Back unchanged) |
| 08 | `v2-08-greet-summary.html` | 8. Greet, then the run facts one at a time | Runs in, Hug, Money, Distance, New best! | 3.0 s | 4 client (WakeReveal greet; RevealUI run facts replace ShowSummary; BodyPose hugLow) |
| 09 | `v2-09-tailwind-home.html` | 9. Tailwind home (no dip to black) | The tailwind, Lift off, Wind wipe, home | 2.0 s | 4 client (CutsceneClient finishes with the tailwind instead of the cover fade) |
| 10 | `v2-10-repeat-landing.html` | 10. Repeat landings: skip rules (the pick never skips) | Landings 1 to 3: full, Landing 4 on: skip sign, Tap skip in beats 1 to 4, The pick: never skips, Uncork, skip to the reveal's end, Skip again: the whisk-away still plays, Legendary and up: never cut short | illustrative 7.3 s | 3 server (saved Landings count), 4 client (CutsceneClient skip rules; WakeReveal jumps to the pick or the reveal's end) |

Timing changes against the plan: beat 1 runs 2.2 s instead of about 1.5 s (each story fact needs about 0.4 s to read);
Epic (4.4 s) and Legendary with a fake-out (6.2 s) have no plan number, so these are the board's proposal.
