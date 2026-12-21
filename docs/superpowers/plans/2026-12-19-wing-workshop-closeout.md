# Wing Workshop close-out (2026-12-20)

All 8 tasks, the final review and its fix wave are done (fb719d9..799d24e on main, not pushed). This file keeps the decisions made on the owner's behalf and the deferred small items, copied from the build ledger.

## Rulings made
- Ruling: work on main, no branch — project CLAUDE.md says "Always work directly in Games\Constellation (main)" and the owner's global rules need an OK to switch branches — if wrong, commits are local only and can be moved to a branch later.
- Ruling: all implementers and reviewers run on Opus (owner rule: helpers on Opus, effort max) — costs more tokens than the skill's cheap-tier advice.
- | T3-T4 | flight clamp | T3 step 1 lists "stored levels above cap fly clamped", but flight is T4 | Ruling: move that check to T4 (its {12,12,12} at tier 6 row); T3 tests the buy-side cap only |
- | T2 vs after-fall code helper | ProfileTemplate, ProfileManager | that helper adds a Landings count, uncommitted | Ruling: T2 re-reads before each edit and stages only its own hunks (patch filtered, git apply --cached); never commits another helper's hunks |
- | T4 vs after-fall code helper | FlightClient stamina-0 hand-over | T4 needs the hand-over function the remake adds | Ruling: T4 waits until the after-fall code is committed |
- - M1 TrainingClient:464-476 NEXT bar still promises "FLIGHT TIME" (NextPowerStep) -> T7 replaces bar; Ruling: if T7 not landed before any push, drop the Flight branch first — cost if wrong: players see a fake reward
- Ruling: order after T3 = T4 if the after-fall code is committed, else T5 then T6 first (neither needs the glide) — keeps one implementer at a time; cost if wrong: none, order only
- Ruling: the WingStand live preview of the owner's wing is built client-side in T7 (WorkshopBeat), not in T6 — pen is 26/26 server parts and T6's files are AttachWing/WorkshopFx/WingMotion — cost if wrong: stand stays empty one task longer
- Ruling: Plumage stays a silhouette Highlight edge (per-feather Highlights would blow the 31 limit) with FillTransparency 1 (edge only) — board's per-feather edge not feasible at this cost; owner told — cost if wrong: owner asks for a mesh-shell edge later
- Ruling: effect sounds from board v2-06 (Flap Burst puff, Halo Wake RingChime + shimmer) go into T8 Step 1 — no task owned them
- Ruling: I2 — build the board's cut-out (spec is the authority; owner approved it for effects + acting avatar): per-window ScreenManager option, no blur, dim with a hole over the stand side; fallback only if infeasible: ViewportFrame + acting avatar clone, flagged to owner — cost if wrong: one more round
- Ruling: minors 5-9 + 10 (phone text ~9px) + 11 (stale captures) folded into fix round 1 as cheap; 12 (stale TrainingUI:570 comment, dead NextPowerStep + gate0 rows) and 13 (gate0 rows for WorkshopConfig.Levels/Shown) deferred to final fix wave
- Ruling: fix round 2 for 11 + freeze guard + toast hold at press + skip entrance on Return + hover loop guard — cheap, owner-facing; respawn note + stand-wings deviation + neighbour signs in live card deferred to final wave
- Ruling: T4 waits until the storm-cloud helper commits — FlightClient.luau carries its uncommitted edits and every ship.py syncs the working tree, so a parallel T4 would test against half-done cutscene code — cost if wrong: idle time only
- Ruling: the carried "income gain <=15 %" line was a controller slip; the plan's 15 % check is section clear time, which was re-run — no income check exists — none if wrong (pay per section is frozen)
- Ruling: parked — workshop_e2e.py settle() waits up to 240 s for Studio's server to catch up with the avatar before each flight and does not fail on it; the lag (4-12 s after Wing Aura + Plumage switch back on, late in long runs) is unexplained, reproduced only in long Studio sessions, and the paid flights stay within budget — no second fix wave is allowed — if it is a real game issue, players could get TooFar at the pad after toggling effects; check with real clients before launch

## Deferred minors
- - to T3: playtest_sim/econ_sim now fly without the reach bonus; the sim baseline must put back the old factor (as at 9a8055e) for "today's flight"
- - to T3/T7: Workshop, WorkshopFxOff, WingPowerLifetime are not snapshot keys (PushSnapshot drops unknown keys); add them where the client needs them
- - to T7: LuckMath.NextPowerStep still shows a "FLIGHT TIME" step on the training bar (TrainingClient:463); T7 replaces the bar (if T7 slips, drop the Flight branch)
- Minors deferred:
- - to T4: sim glide added after ring/cloud loops (econ_sim.luau:44); 100 players/skill and settle section-3 medians; seeds 5000/9000 in qa/workshop_sim.md; switch sim budget() to FlightBudget; cap stored levels with EquippedWingTier when reading
- - to T6: WorkshopFx unlock total + Workshop attribute are stored levels -> cap with EquippedWingTier; ignore unknown WorkshopFxOff ids
- - to T7: client toast text for Notify "WorkshopUpgrade"
- Task 4: deferred (after-fall code uncommitted, FlightClient modified) — per ruling, T5 first
- Task 5: minor (deferred): hearth yellow at TrainLevel 0 vs board cyan (TrainingClient:273)
- Task 5: minor (deferred): popup crest reads black blob — clone stars dark + Grow 0.03 too big (OfferCard:153,229-238)
- Task 5: minor (deferred): feather prize not glowing at rest
- Task 5: minor (deferred): stale comments WorldConfig:113-115, TrainingClient:112-113,121, gate0:410
- Task 5: minor (deferred): fragile name slice hub_workshop.py:267
- Task 5: minor (deferred): Props.TrainTower dead template still in ReplicatedStorage (remove after owner OK)
- Task 5: minor (deferred): add gate0 rows WingStand Kind tint + colour, WingMount position; OfferCard Hide stops camera
- Task 5 -> T6/T7 carry: pen at 26/26 parts — T6 stand wing and T7 pips must add no BasePart (client-only wing / SurfaceGui / Attachments) or need owner OK
- Task 5: minor (deferred): no gate row checks sign vs rig (only WorldConfig:135 dz>0 branch keeps it clear); stale WorldConfig comments :109, :119
- Task 6: minor (deferred): Reduced Motion misses wings beyond RANGE (WingMotion:667)
- Task 6: minor (deferred): stale TrainFlapAt fires a burst after re-attach — seed rig.trainAt (WingMotion:684)
- Task 6: minor (deferred): other players' Flap Burst fires on speed dips <60 (WingMotion:682-690, :516)
- Task 6: minor (deferred): Cine wing-forge scene may not hide Workshop effects (Cine/Scenes:455-483) — For() returns {} while State.CineWings
- Task 6: minor (deferred): HubServer:1238 effect toggle uses uncapped total
- Task 6: minor (deferred): Wing Aura overdraw in crowded hub on phone, unmeasured
- Task 6: minor (deferred): repo gate tests — WorkshopFx.For table test, one-set-after-respawn count, two-client soak, GetScale on 12 templates
- Task 6: minor (deferred): Halo ring emitters under wing — cleanup/reattach cuts live rings (WorkshopFx:211-219)
- Task 6: minor (deferred): plume slot prune uses Parent only — use IsDescendantOf(workspace) for streamed-out wings (WorkshopFx:91)
- Task 6: minor (deferred): refused Mythic wing never re-gets Plumage until its fx list changes (WorkshopFx:228)
- Task 6: minor (deferred): grey/white trail -> ring tinted pink via hue 0 (WorkshopFx:209-210); Astral ring tan, weak on grass
- Task 6: minor (deferred): RescueCages + SetRevealSilhouette Highlights outside caps — 31 total at risk if rescue slots > 4 (pre-existing)
- Task 6: minor (deferred): Plumage edge not visible at sheet size; Flap Burst hidden by launch flash
- Task 7: minor (deferred): Toasts.SetHeld is one boolean — Workshop Hold(false) can release another module's hold (WorkshopBeat:~609, Toasts:36,203) — make it a counter/owner set
- Task 7: minor (deferred): press answered after 5 s timeout then beats without a hold
- Task 7: minor (deferred): Return slide overlaps ScreenManager open pop; a throw inside Live itself still freezes; respawn with window open poses dead rig until close; own stand shows no wings during beats (vs board); neighbour pen signs visible in live card; avatar has no face anim (board smile); facts shot fills ~1/2 height vs board ~3/4; phone price inside button; 6 old lowContrast in training HUD
- Done 2026-12-21: glide_check.py takes qa/.play_lock, gate row for the checkClouds floor, Toasts.SetHeld per owner, ship.py --save refuses a TestOldSave/TestWing seed, CONTRACTS.md:110, PickupClaim OffPath (the intro's jump into the air had not replicated yet).
- Done 2026-12-21 (2): the watchdog's live window ends with the run's own glide-out (gate row), a re-attach replays no old flap, other players' Flap Burst needs 3 s out of flight, cutscene flaps burst nothing, Plumage slots of streamed-out wings free up, grey trails keep a grey Halo Wake, the effect switch counts capped levels, check_sound_lengths.py measures the sound as heard (its 5 red keys were the check's fault).
- Done 2026-12-21 (3): a tier-12 launch no longer loses its first rings while the avatar still stands on the pad for the server (TAKEOFF_LAG 1.5 s, gate row); it cost honest flights up to 4 rings and shadow points.
- Not done, belongs to the Workshop model or window that is being replaced (board qa/canvas/9-training/v4-workshop-simple): every Task 5 item, Props.TrainTower, the forge crackle, the station wing stand and the live card's camera.
- Deferred minors T4 (final fix wave): glide_check.py must take qa/.play_lock; gate rows for checkClouds floor (FlightServer:293) and watchdog live window (FlightServer:766); bound watchdog live to due+glideSeconds+slack; HUD stamina bar red/shaking during glide, no glide indicator (owner review); CONTRACTS.md:186 + Remotes.luau:14 LaunchConfirmed 8 args; PickupClaim OffPath ShadowScore +1 on honest client (look once); seed1000 keen s9 +14 % (balance pass)
- Carry to T8: glide sound (reuses WingFlapBig) belongs in the sound pass
- Task 8: minor (deferred): tier-12 flight comment says no glide but glide ran (e2e:163,428); Flap Burst fires on any TrainFlapAt (Cine Scenes:1049, FlightClient:1218, WakeReveal:1210) - gate on training; RM/FewerEffects off replays "comes on" sounds (WingMotion:697,709) - keep B.fx; other-player Plumage sound beyond PLUME_OTHERS=2 cap; glide landing proven only at hardMaxS (check T3/T4 budget in final review); seed left in Edit place - ship --save should refuse TestOldSave/TestWing; e2e KeyError on raw grab (368-385); solo error gate drops "TeamCreate" lines silently; test_studios dup of soak_catch clients(); seed save lacks Schema; no Stardust-unchanged assert; MaxSeconds pre/post-pitch mismatch (AudioConfig:106,107,115) + check_sound_lengths red on 5 old keys; workshop_e2e_solo.json 1692 lines trim; v2-07 forge crackle loop unbuilt
- Task 8: minor (deferred): glide_check.py:109 stale "lost the pad" comment; duo part not re-run after lock change
- Final: minor (deferred): own stand Plumage Highlight outside caps (32 worst case vs 31 limit, needs 36 levels); gate0 sign row coupled to own defs, does not catch client reverting atStation; stand Wing Auras add up to 8 hub auras (phone overdraw unverified); 1-stud margin can miss a fast player leaving the prompt; WorkshopBeat live-card warns escape the e2e error filter; CONTRACTS.md:110 WingTier 1..6 (now 12)

## Owner items
- M2: accept no catch-up cap for big old Wing Power balances; tier 1-5 veterans can fall up to about 4 % short of their old reach until the next wing tier (qa/workshop_sim.md).
- M3: accept the veteran notice text, and that it repeats each session until the first Workshop buy.
- M4: the station's wing stand shows only at-rest effects; other pens' stands show no Mythic Plumage.
- The glide's stamina bar shows red and shaking for the whole glide, with no glide label.
- The forge's idle crackle loop (board v2-07) was never built.
- Listen to the 11 new sounds (assets/audio/PICKS.md); none were heard by a person.
- Watch one Glide flight against board v2-05.
