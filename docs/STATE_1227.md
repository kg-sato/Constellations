# Where the work stands (coordinator's notes, 27 December, 09:45)

Owner's orders: BIG_CHANGES_1227.md (word for word), REVIEW_NOTES.md (33 notes), WING_TYPES.md, CREATURES.md, CREATURE_BRIEF.md, WINTER_EGG.md. The owner is asleep or about to be: no questions, choose the recommended way, one summary at the end. Order: finish creatures, wings, sound, winter egg; then sound effects, UI checks, gameplay and progression scaling.

## Decided
- Creature look: carved planes (kit `tools/art/beast_facets.py`, builders `tools/art/beasts/`), hair `_hair.py` (style lock), gear `_gear.py`. On top of the finished ones comes the hybrid step `tools/art/beast_hybrid.py`: **B = mode `cubes`** (bodies in pixel cubes, hair, wings, horns, gear carved) unless the owner says D (`full`) or A (none). Asked twice, not answered yet.
- Every helper begins each text with "meow"; no claim without proof.
- ODDS menu gone until the winter egg. One Roblox account can open the place only once: no second Studio.

## Helpers at work (agent ids)
Sections 1 to 8: aabf6c5f3b988a326, aae6126e60798fe24, ae29cc58359e893c7, aab97095695437c23, a29a3621cee3826c4, ada72b22e208a9d29, aa0407cdbec83ba03, a564f35dd3fc51de0 (last round with gear). Sections 9 to 12: af9985b97d7559c32, a14a05b04436615f6, a102acc3aaedf38f0, a2bc85b1baadb9bdb. Sections 13 to 16: aa822b2d7769a7029, a87c852dc3b3ea1ba, a71cf439a6b7b0d26, a04dc2b2d65619376. Winter creatures and egg: a69292f6fb769b3eb. Gear kit: a2cd06caadb7774c0. Installer, sizes, motion, signature moves (docs/CREATURE_MOVES.md): a15d409fab19fc9c3. Folding wings on Magma Core: abd7be5bb69b6c0b6. Sound (docs/SOUND_MIX.md): aed4bb2ae39492305. Films: reveals aff2ca4f7e472489c, take-offs, events, Boreas a2755596155fb7abf, hub films a722929cb3ac2f94d, training, tree, sandglass abb77e9e0f74dafa5.

## Next steps
1. Each section's line-up (`qa/beasts/line_s<n>.jpg`): look, send back the weakest, compare with `qa/beasts/bar.jpg`. Sheet of all: `python tools/art/beast_sheet.py qa/beasts/sheet_now.jpg 6`.
2. All creatures through the hybrid step (integrate it into `Beast.finish` as an option, triangle caps by rarity), then `tools/beasts_install.py` for all; `PetsConfig` colours if they changed; display names that say Chick, Puppy, Piglet, Hamster, Cub: propose monster names to the owner, do not rename.
3. Signature moves and effects for all: the section builders write them (about 25 lines each) after docs/CREATURE_MOVES.md.
4. Wings: when Magma Core's rig report is in, brief four helpers with four pairs each (WING_TYPES.md, example picture qa/tmp/wing_example.png); each pair its own outline and flight style.
5. Winter egg: server roll, receipt, shop card with percents, ODDS list from docs/parked/OddsCard.luau, hatch film.
6. Check in Studio's Edit that ServerStorage's attribute TestOldSave is empty before every save (a test was cut off at 08:41).
7. UI checks PC and phone with the new creatures (previews, cards, loading screen: AngelCapybara and `ReplicatedFirst.LoadingMascot`, tip sheet), progression scaling (`tools/pace.py`), Reduced Motion, full playthroughs, new clips on both review pages, `ship.py --save` only after telling the publishing chat about `EventsConfig.Frost.StartUnix`, commit, push.

## Section reports (checked against files and pictures)
- 3 Thunder Spire: done, superb; SparkWolf gets a last fix; its builder writes the moves.
- 2 Rainbow Cloudlands: done. To do by the installer's agent: PetGait SpectrumGlider = { "hover", "walk", "walk", "swim" }; SEAT entry for GumdropFrog in tools/art/pet_seats.py (seat_y 5.23 of 6.12 is on the crystals). Rebuild CraterGolem (crystal tips changed 09:34).
- 1 Breeze Valley: done. Installer's agent: PetGait lists CloverLadybug and ZephyrDragonfly as "hover", they have legs now; the ladybug's Clover hangs on Head; GoldenRobin is 10.4 studs wide (pens).
- 4 Starlight Orbit: done. Installer's agent: PetGait StarHamster and PlanetOtter stand on two legs now ("stomp" instead of "walk"); AstroCat has no wings, its Ring is Collar (StarHamster's too).
- Films take-offs, way home 4, Solar, Storm, Boreas: done and synced (not saved). Open: PetVisualController line 628 "attempt to index nil with number" once (told to the installer's agent); Boreas' scarf model is the old soft one.
- 3 Thunder Spire: finished with moves (S03.luau), pushed 37c5c261.
- 6 Zodiac Nebula and 8 Saturnian Ice Rings: built. NebulaDragon (and CosmicLion, MagmaHound, SkyChick) MOVE lines: the installer's agent wrote those four himself. CometTadpole to be rebuilt (_ice.py crystals changed).
- 5 Lunar Crater: built, koala's fur, wolf's mane, jelly's dome being fixed, then moves. 1, 2, 4, 6, 8: last fixes and moves being written (S01, S02, S04, S06, S08, S17). Open: section 7's report, 9 to 16, winter.
- Free helper with full knowledge of the kit and moves: ae29cc58359e893c7 (section 3, finished).
- 7 Mars Magma Core: built; camel's last fix, then moves (S07).
- 2 Rainbow Cloudlands: finished with moves (S02), pushed. Open: GumdropFrog's rider seat needs 1.4 studs ahead (code places riders only by height).
- 1 Breeze Valley: finished with moves (S01), pushed. Listen: CloudPuppy's SpiritCall lasts 5.6 s.
- 7 Mars Magma Core: finished with moves (S07), pushed.
- Winter Egg code (server, shop, odds, hatch film): agent a2755596155fb7abf since 10:10. Constant effects (auras): agent a2cd06caadb7774c0. Free: aabf6c5f3b988a326, aae6126e60798fe24, ae29cc58359e893c7, aa0407cdbec83ba03 (planned for the wings, four pairs each, once the rig report is in).
- 4 Starlight Orbit and 6 Zodiac Nebula: finished with moves (S04, S06), pushed. Decided: PlanetOtter's home is the ground.
- Free too: aab97095695437c23, ada72b22e208a9d29.
- 8 Saturnian Ice Rings and the three sold creatures: finished with moves (S08, S17), pushed. Free: a564f35dd3fc51de0. Only section 5 of the first eight is still on its last round.
- SIGNS (10:20): real runic letters found on LunarWolf, ScorpioScorpion, GravitonHippo, _gear.runes, _moon.runes, _s14_tree (several are hate symbols). Rule in CREATURE_BRIEF.md (last section) and helper_rules.md; own SIGNS in _gear.py. Being replaced and rebuilt: a29a (LunarWolf, CraterGolem, SparkWolf, EmberWyrm, MeteorManta, AuroraStag), a2bc (scorpion), a14a (hippo), a87c (tree), a692 (WinterEgg). Before installing: look at every sign once.
- 5 Lunar Crater: finished with moves (S05), NOT committed before the signs are replaced.
- 12 Astral Pantheon: built, superb; signs, giraffe, bear's back and moves S12 under way.
- Winter: six creatures and egg built, superb; signs, small egg, owl, moves and auras S17 under way.
- Auras: 124 of 135 written (Auras/S01..S17, engine CreatureAura.luau, tools/aura_check.py); install together with the models. Still to do: eleven whose models came later, and the six of winter.
- docs/WING_RIG.md: ordered from agent abd7be5bb69b6c0b6, then four helpers with four pairs each.
- Progression scaling, first look (10:30, tools/pace.py 60 240 for all four kinds of players): sections stay close to the target line (average 90 min to the last wings, casual 99, keen 73, trainer 104; largest gap: trainer's section 8 +2.7 min, section 13 +2.8). No change needed now. To redo at the end with the measured lengths of the new films (TIMES in tools/playtest_sim.py) and one full playthrough.
- FOR THE OWNER (final report): by a wrong filter the installer uploaded about 23 models too early (10:09), private models in his account, none in the place, nothing published. Three carry the old signs: AuroraStag 102666024541277, CraterGolem 106682665809420, EmberWyrm 95047482070798. He decides whether to archive them in the Creator Dashboard. The old signs are also in the history of the public repo (SparkWolf, EmberWyrm, MeteorManta, AuroraStag; replaced by the next commit). tools/beasts_install.py now needs Ids or "all" and has a HOLD list (eight Ids: clear it when the new signs are looked at).
- 9 Cyber Mothership: built, fine; cobra larger, moves S09 under way (af9985b97d7559c32).
- Wings: guide docs/WING_RIG.md, outlines, folds and flight styles of all pairs in docs/WING_TYPES.md (last section). Five new helpers since 10:45, three pairs each: W1 = 1, 5, 13; W2 = 2, 6, 12; W3 = 3, 8, 11; W4 = 10, 14, 16; W5 = 4, 9, 15. They work offline; installing is mine (voxel_wings_swap.py), after abd7be5bb69b6c0b6 has closed the two open points (standing pose, enlarging).
- Wing helpers: W1 a5f8173694f8cbc6b, W2 a14278604546f6b14, W3 ae10b7d2cd7bc1f51, W4 aae047ca092ceda9f, W5 ab664236608505fac.
- 10 Event Horizon: built (a14a05b04436615f6); pangolin's last fix, moves S10.
- 11 Mount Olympus: built (a102acc3aaedf38f0); boar larger, beetle's back, moves S11.
- 12 Astral Pantheon: finished with moves (S12), signs clean, committed. It can come off the installer's HOLD list (ScorpioScorpion).
- Winter: six creatures, WinterEgg and WinterEggSmall finished with moves and auras (S17), looked at, committed.
- 5 Lunar Crater: finished with moves (S05), signs clean, committed. HOLD list now: SparkWolf, GravitonHippo, CloudPuppy, TempestRhino, StormDragon (S-shaped bolts become forked: agent ae29cc58359e893c7).
- vfx_rune_ring.png (reveals, ScreenKit) redrawn: band of constellations instead of rune-like marks; upload and UIAssetIds sync queued (qa/tmp/ring_up.txt), then commit src/shared/UI/UIAssetIds.luau and assets/ui/uploads.json.
- Folding wings: standing pose proven in the game (qa/progress/fold/001, 002); the enlarging fix waits for Studio.
- 16 First Light: built (a04dc2b2d65619376), signs clean; beaver's fur, moves S16.
- 9 Cyber Mothership: finished with moves (S09), looked at, committed.
- 14 World Tree: built (a87c852dc3b3ea1ba), signs clean; sloth, moves S14.
- 10 Event Horizon: finished with moves (S10), looked at, committed.
- 13 Chrono Sanctum: built (aa822b2d7769a7029), signs clean; ptero, moves S13.
- 15 Starsea Lagoon: built (a71cf439a6b7b0d26); swordfish, moves S15.
- 11 Mount Olympus: finished with moves (S11), looked at, committed.
- 14 World Tree: finished with moves (S14), looked at, committed.
- Forked lightning on CloudPuppy, TempestRhino, StormDragon, ThunderOwl, SparkWolf, TeslaEel, LightningGriffin: looked at, committed; nothing is on HOLD any more. ZeusEagle keeps its one thunderbolt (one zigzag to each side of the grip, mirrored: the classic form, no pair side by side).
- Hybrid look (pixel cubes with carved details) for all creatures as a second set: agent ae29cc58359e893c7 since 11:35, into assets/models/BeastsHybrid (not to be committed before the choice).
- 16 First Light: finished with moves (S16), looked at, committed.
- Training, Sky Tree, Sandglass (agent abb77e9e0f74dafa5): notes 5, 23, 24, 25 done, looked at, synced, not committed; leftovers: grey first moment of the pit, faces in one plane, gates to at most 24,000 triangles. Folding wings: enlarging proven in Studio.
- Folding rig finished (agent abd7be5bb69b6c0b6): Magma Core on it, driver committed. To see later: shop card and preview with the new wing, opening film, 7_s and home1 after the standing fix, turns and braking, a second player, wing sound (WingCrystal).
- 15 Starsea Lagoon: finished with moves (S15), looked at, committed.
- 13 Chrono Sanctum: finished with moves (S13), looked at, committed.
- ALL 141 creatures finished and pushed (08027553), 120 in the open place since 10:49. Seen in the game: pens overcrowded in the back half, click on a pet in the own pen does nothing (camera Scriptable), 1,034 draw calls for 70 pets, TierAura's old props circle rare ones. Orders: a15d409fab19fc9c3 = pens, clicks, far twins, last 21, sheets and fault list; a2cd06caadb7774c0 = TierAura and look at all effects in the game.
- Winter Egg code: chances, products, roll and receipts proven (gate0 PASS, shop_receipts PASS, real receipts in Play); film, ODDS list, Frostfall window, phone wait for Studio.
- Wings W3 (ae10b7d2cd7bc1f51): ThunderWings final, SaturnWings fan larger, OlympianWings being redrawn. abd7be5bb69b6c0b6: styles per pair, installs the pairs, wing sounds.
- Sound (agent aed4bb2ae39492305): done, 64 of 64 lines pass, docs/SOUND_MIX.md, committed; nobody has listened. Next for him: sounds of the 141 moves, way home 2 s, purchase popup, Uncommon's quiet music, one last run at the end.
- Wings looked at: final design = ThunderWings, PrismFeathers, AstralWings, HorizonWings, FirstLightWings; one more round = SaturnWings, OlympianWings (W3), GalaxyWings (W2), CanopyWings (W4); still first round = FeatherStarter, LunarShards, ChronoWings (W1), AeroJets, CyberWings, TideWings (W5).
- Hub films (agent a722929cb3ac2f94d): notes 19 to 22 and 26 to 28 done, looked at, committed (shared files like Sets, film_lab, light.json, uploads.json come with the training group).
- Wings LunarShards, ChronoWings final; FeatherStarter after its tucked pose. Hub films' daily is claimed at login (two comments still say never on join: EventsConfig 135, ProfileTemplate 76): correct the comments.
- Winter Egg: secret shown openly, card hidden until all three products have Ids (proven). For PUBLISH_HANDOFF.md at the end: products WinterEgg1/3/10 (79/199/599 suggested, "paid random items" to be declared in the content questionnaire); other Shop products without an Id show "Coming soon" on a click: create all Ids before release or hide them.
- Reveals (agent aff2ca4f7e472489c): notes 9 to 15 answered, looked at, synced, not committed; Divine's sun being redrawn; then all fifteen reveals once with the new creatures. TELL THE OWNER: the eye also left Sacred and Celestial (unasked); it stays by turns in the eight films he called good.
- Wings GalaxyWings, PrismFeathers, AstralWings final; builder a14278604546f6b14 done. Free to install: Thunder, Lunar, Chrono, Galaxy, Prism, Astral.
- Wings AeroJets, CyberWings, TideWings: designs accepted, styles thrust and manta being fitted (ab664236608505fac). Open designs: OlympianWings, SaturnWings (larger fan), CanopyWings.
- Wings FeatherStarter final (a5f8173694f8cbc6b done). Seven free to install: 1, 2, 3, 5, 6, 12, 13.
- Wings AeroJets, CyberWings, TideWings final (ab664236608505fac done). Free to install: 1, 2, 3, 4, 5, 6, 9, 12, 13, 15. Flame points for tier 4 and 9 are in the report: bones WingL_Jet/WingR_Jet at (0, 1.28, 0.74) along +Y; WingL_Arm/WingR_Arm at (-1.14/+1.14, 2.08, 0.74).
- 141 creatures and far twins in the place (70 pets: 1,034 to 339 draw calls), pens in rows by real size; open: click on own pen pets (camera Scriptable), sheets 1 to 16, fault list.
- Wings OlympianWings and SaturnWings final (ae10b7d2cd7bc1f51 done). Free to install: all but 10, 16 (small numbers) and 14 (redrawn). My window check with the new creatures is queued as ui1 (qa/tmp/ui1.txt, qa/overlap/newworld, qa/d22_pets).
- ALL 16 WINGS DESIGNED: HorizonWings, CanopyWings, FirstLightWings final too (aae047ca092ceda9f done). Known: at Wing Size 1.3 First Light's sabres go 0.6 into the grass (tuck shorter with size, rig owner).
- Loading tips sheet redrawn with the new capybara (tools/art/loading_pets.py); upload queued (load0, qa/tmp/tips_up.txt), mascot and pictures queued (load1, qa/tmp/load1.txt, qa/loading27).
- Old measures found: FusionWays SEATS (with a722929cb3ac2f94d), gift short's borrowed feet (same helper).
- WINGS IN THE GAME (11:50): 1 to 6, 8, 9, 11, 12, 13, 15 and 7; sheets qa/progress/fold1/T01 to T06; 10, 14, 16 in the second job. GitHub has the drawings, the built models assets/models/VoxelWings/* still to commit.
- ALL 16 WINGS IN THE GAME and pushed (b498a452); picture qa/beasts/all_wings.jpg sent to the owner. Queued by me: ui1 (windows PC and phone), load0/load1 (loading), save1 (saves the place, qa/tmp/save1.txt).
- Window check with the new creatures and wings (qa/overlap/newworld, qa/d22_pets): fine; fixed: day 7's creature covered its name, "Call Back" docked over the Away Bonus on PC, luck banner touching the pill on phones (DailyScreen, RescueUI, HUDController, CutsceneClient); second look queued as ui2 (qa/tmp/ui2.txt, qa/overlap/newworld2).
- HYBRID SET COMPLETE (12:20): assets/models/BeastsHybrid (254 MB, never commit), 141 of 141 pass tools/hybrid_check.py, 1.24 times the triangles, picture qa/beasts/hybrid/choice.jpg sent to the owner. Carved (A) stays in the game; my view after seeing all: A is cleaner. HIS DECISION: A or B. Worse in cubes: SpiralNautilus, SabreCub, BlizzardTitan, CraterGolem, MarbleCerberus, OracleDolphin, TwinkleSeahorse.
- Two last doubtful figures (StarclawCrab's back, CometTadpole's cheek and forehead) and a last look at all 141: ae29cc58359e893c7.
- 18 creatures redrawn (signs), committed with the far twins (assets/models/Beasts/far, 54 MB); a15d409fab19fc9c3 has to install these 18 and their twins again.
- Sound of all moves done (65 of 65 lines, 262 keys play), synced, committed; the last measured run at the end is his (aed4bb2ae39492305).
- Wings: buy films of 2, 4, 5, 6, 9, 10 looked for pieces of the old pairs: repaired by abd7be5bb69b6c0b6, being filmed. Sandglass hiding the back: decided, stays (a cloak of terraces).
- Repository: 3.55 GiB packed, 1.8 GB in the tree; GitHub recommends staying under 5 GB: tell the owner (old model versions could move to Drive).
- Training, Sky Tree, Sandglass finished (abb77e9e0f74dafa5): gates 17,398 to 22,773 triangles, no flicker, real purchase proven. Everything in src, tools, docs, assets committed 12:45 (without BeastsHybrid, PetsLit).
- Coordinator's own tools now in the scratchpad folder coord (csheet.py, raw.py, safesave.py): another helper overwrote %TEMP%/sheet.py.
- Loading screen (12:55): new capybara smaller on its orbit (title free), the leap aims at its face, tips sheet with the new capybara uploaded; seen in the offline preview; real check queued as load2 (qa/loading27b). FlightClient.luau stands at Luau's limit of 200 locals at its top: new code goes into modules, never a new top-level local.
- ZeusEagle's double zigzag bolt is replaced after all (ae29cc58359e893c7, then installed again by a15d409fab19fc9c3): BLOCKS PUBLISHING until done. Divine's sun fixed and looked at. Clicks in the own pen answer; gate0 0 fails.
- Save attempt 13:10 REFUSED by the safety check: ServerStorage attribute QALabAt (film_lab) was set. Place still on version 1373 in the cloud.
- PLACE SAVED 13:20: cloud version 1537 (TeamCreate), test marks cleared; nothing published. Command: python tools/studio_lock.py --next main -- python <scratchpad>/coord/safesave.py
- Overlaps fixed and seen again on PC and phone (qa/overlap/newworld2).
- WINTER EGG FINISHED (a2755596155fb7abf): gates PASS, 4,000 eggs as shown, real receipts, films looked at. Owner on the site: three products (79 / 199 / 599), their Ids into ShopConfig, "paid random items: yes" in the questionnaire. Differs: full bag takes bought pets directly; Skip Pet Reveals = notice instead of film.
- Review pages: a2755596155fb7abf prepares them (qa/rp), publishing is mine.
- 27 Dec about 19:30: all 141 creatures installed (a15d…, commit 401055e5), 70 pets 60 fps here. a15d… now repairs the faults on its list (sliding paws, stiff gliders, ground contact, parts, two weak moves, white board near the pens).
- Loading screen: the capybara turns its head in the leap (eyes seen); last film = job load3.
- Pace with the new film lengths (econ_sim FILM): last wings average 92, casual 102, keen 73, trainer 104 min; sections stay close to the target line. NO CHANGE NEEDED.
- Review pages built by a2755… (190 + 84 cards); both databases empty, his answers are in qa/rp/owner_notes.json. PUBLISH LAST, once all films are final: `python tools/review_page.py build`, page 1 has more than 256 files (two uploads), old files must go.
- Test round on the new models: jobs testsA/B/C, logs qa/tmp/t1/<test>.txt, summary qa/tmp/t1/A.txt B.txt C.txt.
- Test round on the new models: A = perks 120/120, warp/airship, workshop, frost logic fine (failures were the tests' own: phone screen left over, longer Frost window, sounds that give way; repaired, warp + frost run again as testsA2). B = full bag 50 pets, pens, bag cues, daily, gifts, time away PC + phone, pick by real click: 0 errors; offer_probe updated to the 7-part training portal, runs again (offer2). C = wake, 21 resets, 2 players x 12 flights, leaks, hub cost, walk, hub, pad, first minute, training 14/14: all PASS, 0 errors.
- 16:25: place saved in the cloud as version 1580 (nothing published). All feature tests PASS on the new version (warp 41, frost 27, perks 120, workshop, offer 35, wake, reset 21, soak, training 14). flash_check over 408 clips: only the short reveals from Sacred up were too fast; corrected in RevealRamp by aff2… (job lab-revflash).
- Wings: all points done (abd7…); last: Rainbow's tuck more open, sheet fold_tucked.
- 17:45: ALL helpers finished (wings, reveals, egg, installer + repairs, lights + Reduced Motion, hub films). Place saved as version 1590 (16:58), TierAura after it only in the open session: SAVE AGAIN. 70 pets: 60 fps, 1.32 ms scripts, 372 draw calls.
- Running: qa/tmp/final_films.sh = 64 films once more with the new look (workers fina finb finc find fine finp, results qa/tmp/ff.txt). THEN: flash_check on them, `python tools/review_page.py build`, publish both pages, then `progress_log.py full 170 audit_pc` and `full 170 audit_phone dev=phone_20x9 calm`.
- 18:00: REVIEW PAGES PUBLISHED (private). Page 1 "New for you" https://claude.ai/artifact/8DgpfAop61Us9iGLvCVYta slug 3a756fd5-5712-4dc1-9ffe-5edeee3e167b version 1798412206-3d68 (190 cards, 297 files). Page 2 "The rest" https://claude.ai/artifact/UejTfAeepzK7UJLWghcVZs slug dfeb6e13-3ddd-41d3-9d72-c2a077e0c47a version 1798412359-49b8 (88 cards, 194 files). His answers: collection "notes" in both. For a change: build, then send only index.html, the t-*.js and the changed numbers (patch).
- 17:49: play1 = full PC playthrough (qa/tmp/play1.txt, qa/progress/audit_pc). Next: phone with Reduced Motion.
- One broken clip left out: rv_Epic_end (qa/tmp/bad); film again when Studio is free.
- 27 Dec 20:30: SECOND REVIEW ROUND, list docs/REVIEW_NOTES_2.md. Out with helpers: wing films to the template (a74aa1fdba08afa5a 2-4, afdc6504e2d2d9936 5 6 16, a4898b30399904a51 7 8 15, aafe862f1b0d63dc6 9 10 14, af861aa9753e97c28 11 12), abd7… five wing notes + take-off lens, a2755… egg card + place + pill + page notes fix, a15d… roaming pens, ae29cc58359e893c7 mixed look (six test creatures, owner decides), a6611a7a28b7dced0 (Fable) CALL THEM BACK place. OPEN: Sky Tree film wings (row 12), give to abb77e9e0f74dafa5.
- Frostfall = 21 days, egg with it. Playthrough PC: new save to last wings 109 min, 87 flights (qa/progress/audit_pc*). Phone playthrough still to do.
- Blank map at speed FIXED (SectionAhead, SectionReady, WarpLaunch; tools/ahead_probe.py). Place must be SAVED after it: the 1,196 map pieces are PersistentPerPlayer now.
- 21:50: place saved 1630. Studio is being restarted by the owner (21 GB commit after 8 days); all jobs held by qa/tmp/c6/hold.sh, release = create qa/tmp/c6/go. After the restart: check the MCP connection and qa/studio_lanes.json (Studio id).
- Wing films DONE and committed: 5 6 9 10 11 12 14 16 (13 = model). Still out: 2 3 4 (a74aa1fdba08afa5a), 7 8 15 (a4898b30399904a51).
- HUD: one popup at a time, buttons right + island top on phones, two rows over 4. Pens roam (827dbd6a). CALL THEM BACK place committed, background pass out (a6611a7a28b7dced0). Sky Tree wings last filming (abb77…). Egg last phone recording (a2755…).
- Look of the creatures: he answered "A after everything", asked whether A stays as is or gets the new eyes and jewellery: OPEN. Test pieces kept in qa/beasts/mix/keep and tools/art/beasts_mix/_fine.py (uncommitted).
- Review page 1 updated 20:57 (version 1798423020-dcc0); page 2 NOT yet (build and publish when the last films are in).
- 22:00: the PC may be restarted (Windows itself holds 8.6 GB after 8 days; Studio is already closed). My tools are copied to qa/tmp/c6/coord_backup (csheet.py, raw.py, safesave.py, helper_rules.md). After the restart: open Studio with the cloud place, check the connection, then wake these helpers by SendMessage: a4898b30399904a51 (films 7 8 15), a6611a7a28b7dced0 (CALL THEM BACK background), abb77e9e0f74dafa5 (Sky Tree wings, phone clip), a2755596155fb7abf (egg, phone clip); read the report of a74aa1fdba08afa5a (films 2 3 4). Uncommitted on disk: their files under src/client/Cine and src/client/UI.
- Films 7 8 15 committed (673336fd). AFTER THE RESTART first: `python tools/studio_lock.py ffilm -- python tools/studio.py sync WingStage Sets SetsForge SetsPhoenix SetsLagoon`, then `python tools/film_lab.py ffilm 7 8 15 fresh` (last colour changes not filmed yet); if ForgeSmith, PhoenixWings or LagoonGiant is missing in Assets.FilmSets: `python tools/film_sets_swap.py Forge Phoenix Lagoon --no-upload` under the lock. Then save the place.
- When the owner writes "done" after the restart: check the Studio connection and go straight on with the game. The talk about PC memory, Windhawk and the taskbar is closed; do not bring it up again.
- 23:30 AFTER THE RESTART: Studio connected (id in qa/studio_lanes.json), place still 1630 in the cloud, SAVE AGAIN. All 14 wing films, Sky Tree wings, egg committed (a392c889).
- 23:30 OWNER, THREE NEW ORDERS: (1) characters designed for the films in the new cube look = MIX (his "A after everything" was misread by me as "look A stays"; it answered "Should I change all 141 creatures to this mixed look?"); (2) walking and movement of all pets on the level of the wings; (3) Shop layout like TSR, mixed widths. Out: ae29cc58359e893c7 = film figures in MIX + docs/MIX_LOOK.md, then ALL 141 creatures with several helpers after the weekly reset (1:00); a15d409fab19fc9c3 = movement; a2755596155fb7abf = Shop layout.
- WingStage.Beat: the lens follows him with Reduced Motion too; check = qa/tmp/wbeat.txt, then commit.
- 23:55 OWNER, FOURTH ORDER: the places of all films must look like the main game (cubes, steps, studs): audit docs/LOOK_AUDIT.md. Lead afdc6504e2d2d9936: kit tools/art/film_kit.py + docs/FILM_KIT.md + sample film 5. THEN: a74aa1fdba08afa5a films 2 3 4, a4898b30399904a51 7 8 15, aafe862f1b0d63dc6 9 10 14, af861aa9753e97c28 11 12 13, a6611a7a28b7dced0 call back, a722929cb3ac2f94d gift + bundle, a2755596155fb7abf egg. Review pages only after that.
- 28 Dec 00:15: Shop done (d5661e78). Walks: six of 18 plans done (b5bbe251), a15d409fab19fc9c3 does the rest (pet_walk_2). Film look: sample film 5 accepted (afae43b3), all others out: a74… 2 3 4 (look_w02_w04), afdc… 6 16 (look_w06_w16), a489… 7 8 15 (look_w07_w15), aafe… 9 10 14 (look_w09_w14), af86… 11 12 13 (look_w11_w13), a661… call back (look_home), a722… gift + bundle (look_gift_bundle), a275… egg (look_egg). Figures: ae29cc58359e893c7 (film_figures.jpg), then docs/MIX_LOOK.md and ALL 141 creatures.
- After all of it: commit, save, full film round, review pages 1 and 2, phone playthrough, hand-over.
- 28 Dec 01:05: weekly usage reset. FIGURES of the films done (6b4ded3f; ae29cc58359e893c7 free, answers questions about the kit). Egg mountain done (c4623d4b). ALL OTHER CREATURES in the cube look started, job sheet %TEMP%\mix_brief.md (copy qa/tmp/c6/mix_brief.md), helpers by number: 1 ace2802ba959885e9 (sec 1, 2), 2 a64d8f3c855d525a8 (winter, 3), 3 a8161768f87731ed4 (4, 5), 4 a228a21051d5d8ff1 (6, 7), 5 a43b97626c396b0dd (8, 9), 6 aa24554cd4c55d389 (10, 11), 7 a9da7a424020a9561 (12, 13), 8 a9785cf604e6d95e8 (14, 15a), 9 a031bf5eb7419b2bc (15b, 16). Sheets qa/beasts/mix/sheet_<n>.jpg.
- THEN: ae29 looks over all 141 sheets; far twins again; install all by a15d409fab19fc9c3 (textures, uploads, far models, wing_folds.py, icons and pictures of the Index/Shop/cards again, loading tips, eggs' ten); eyes blink and look (EyeL/EyeR); 70 pets 60 fps; ten-egg film: lighter creatures. assets/models/BeastsMix is NOT in git (about 280 MB when whole): decide (Drive or git) at the end.
