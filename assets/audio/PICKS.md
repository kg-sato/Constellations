# Audio picks (S6, Wave 3, 2026-12-07)

Source: `assets/audio/candidates.json` (Creator Store search by the coordinator, filtered to licence-safe creators: Roblox, ProSoundEffects, APMOfficial, DistrokidOfficial). Picked by name, description and listed duration only: nobody has listened to them yet. `MaxSeconds` in `src/shared/AudioConfig.luau` is the longest TimeLength accepted by `tools/check_sound_lengths.py` (+0.05 s). "?" = duration not listed; the gate measures it.

"Reused" = the key had no candidates of its own, so a candidate from a related key is reused (often with a fixed `Pitch` so it sounds different).

| Key | Asset id | Creator | Name | Listed s | MaxSeconds | Why / notes |
|---|---|---|---|---|---|---|
| UIClick | 15675032796 | Roblox | Roblox_UI_Small_Click | ? | 0.4 | Roblox's own UI pack, small neutral click for every button |
| UIOpen | 15675059323 | Roblox | Roblox_UI_Bright_Click | ? | 0.4 | Reused (UIClick candidates): brighter click for screen open |
| UIClose | 15675059323 | Roblox | Roblox_UI_Bright_Click | ? | 0.4 | Reused: same click at Pitch 0.82 so close reads "down" |
| UIError | 9119717950 | ProSoundEffects | Switch Clicks Metallic Dull Pops 7 | 0.4 | 0.45 | Reused (UIClick candidates): dull pop at Pitch 0.75 = soft "nope" |
| Purchase | 9126073318 | ProSoundEffects | Synth Sparkle Tone High Pitch Bell Tone Ding | 1.6 | 1.7 | Reused (Notify candidates): bell ding; pairs CoinGain |
| CoinGain | 9126076030 | ProSoundEffects | Synth Sparkle Tone High Pitch Tone Burst Ping | 0.9 | 1.0 | Reused (PickupChime candidates): ping at Pitch 1.25, climbs on quick repeats |
| Notify | 17208361335 | Roblox | Roblox GUI - Notification High | ? | 2.0 | Roblox's own notification sound |
| TimingTick | 9119717523 | ProSoundEffects | Switch Click On Or Off Toggle Button 2 | 0.4 | 0.45 | Reused (UIClick candidates): crisp tick at Pitch 1.35 |
| TimingPerfect | 9126072453 | ProSoundEffects | Synth Sparkle Tone High Pitch Bell Tone Burst Ding | 1.4 | 1.5 | Reused (PickupChime candidates): bright chime; pairs LaunchThump; +6% pitch per Perfect streak |
| TimingGood | 9126076030 | ProSoundEffects | Synth Sparkle Tone High Pitch Tone Burst Ping | 0.9 | 1.0 | Reused: same ping at Pitch 0.9 (milder than Perfect) |
| TimingMiss | 9119718889 | ProSoundEffects | Switch Clicks Metallic Dull Pops 22 | 0.6 | 0.65 | Reused (UIClick candidates): dull pop at Pitch 0.75 |
| LaunchThump | 9113551901 | ProSoundEffects | Boom Thump Rattling Impacts Light Crunch 3 | 1.2 | 1.3 | Shortest punchy boom thump |
| LaunchWhoosh | 9125805579 | ProSoundEffects | Rising Whoosh Hissing Build Up Ascending Swoosh | 1.1 | 1.2 | Rising = take-off |
| WindLoop | 9119413023 | ProSoundEffects | Spaceship Hover Hollow Air Rush Drone 2 | 17.8 | 18.5 | Steady air-rush drone, longest = least audible loop seam; volume/pitch follow flight speed. Listen check: description mentions "insect sizzle" |
| RingChime | 9116394545 | ProSoundEffects | Magic Glows Soft Clusters Of Chiming Hits 1 | 2.1 | 2.2 | Celestial chime (two-element: chime) |
| WingFlap | 9120778936 | ProSoundEffects | Wing Flap Up Down Movement 4 | 0.6 | 0.7 | Day 10: a real wing flap, one per downstroke; pitch 1.25 / 1.12 / 1.0 for tiers 1 to 3 |
| WingFlapBig | 9120779671 | ProSoundEffects | Wing Flap Up Down Movement 7 | 0.8 | 0.9 | Day 10: longer flap at Pitch 0.86 for the tier 6 wings |
| WingJet | 9113069681 | ProSoundEffects | Air Fingers Short Swooshing Bursts Sucking 3 | 0.9 | 1.0 | Day 10: short air burst for the tier 4 thrusters |
| WingCrystal | 9126073001 | ProSoundEffects | (PickupChime) | 1.2 | 1.3 | Day 10, reused: quiet chime on a pentatonic scale for tier 5 |
| FallWind | 9119462099 | ProSoundEffects | Spiraling Wind Data Tunnel Travelling 1 | 18.0 | 18.5 | Day 10: rushing air of the fall (loop) |
| Heartbeat | 9113042060 | ProSoundEffects | Acoustic Whomps 6 | 0.9 | 1.0 | Day 10: soft low thump at Pitch 0.8, played twice as a heartbeat in the dark |
| BreathIn | 9114554949 | ProSoundEffects | Gasp Deep Inhale And Exhale 4 | 1.8 | 2.0 | Day 10: the breath on waking up |
| BodyThud | 9114458645 | ProSoundEffects | Fist Hit Sofa 7 | 1.0 | 1.1 | Day 10: soft body thud under black |
| PetGreet | 9114279576 | ProSoundEffects | Electronic Beeps Alien Birds Chirps 5 | 1.2 | 1.3 | Day 10: a glittery creature chirp for a pet's greeting, pitched by its size |
| WakeChime | 9116418035 | ProSoundEffects | (LandingChime) | 3.3 | 3.4 | Day 10, reused: quiet shimmer as the eyes open |
| RingBody | 9113042060 | ProSoundEffects | (Heartbeat) | 0.9 | 0.6 | Day 11, reused: soft whomp at Pitch 1.35. Was a rock impact (9118687058), which sounded like stone |
| PickupChime | 9126073001 | ProSoundEffects | Synth Sparkle Tone High Pitch Bell Tone Ding | 1.2 | 1.3 | Bright ding |
| PickupBody | 9114458645 | ProSoundEffects | (BodyThud) | 1.0 | 0.6 | Day 11, reused: cushion pat at Pitch 1.45. Was a rock impact (9118686853) |
| CloudHit | 9114277757 | ProSoundEffects | Electric Zaps 12 | 1.1 | 1.2 | Storm cloud = electric zap, shortest of the set |
| CloudShatter | 9126229255 | ProSoundEffects | Whoosh By Fast Airy Swooshing Whipping Thuds | 1.2 | 1.3 | Reused (LaunchWhoosh candidates): airy puff for a harmless cloud bursting |
| StaminaSputter | 9120749311 | ProSoundEffects | Wind Burst Alien Vortex Blasts 8 | 2.2 | 2.3 | Reused (DiveWhoosh candidates): short growly wind bursts = wings sputtering |
| GateShatter | 9119913337 | ProSoundEffects | Taillight Break 1 | 1.4 | 1.5 | Only candidate; glass smash fits the crystal arch gates |
| DiveWhoosh | 9113080773 | ProSoundEffects | Airy Pass By Fast Breathing Rush Of Air 3 | 1.9 | 2.0 | Closest length to the 1.5 s dive |
| LandingBoom | 9113042060 | ProSoundEffects | (Heartbeat) | 0.9 | 1.4 | Day 11, reused: deep soft whomp at Pitch 0.65; pairs LandingChime. Was a rock impact (9118688017) |
| LandingChime | 9116418035 | ProSoundEffects | Magic Tone Falling Shimmer Flanged 3 | 3.3 | 3.4 | Descending twinkles as the player lands |
| RevealPop | 9120442381 | ProSoundEffects | Vocal Clicks Tongue Throat Suction Pops 9 | 1.2 | 1.3 | Reused (UIClick candidates): cartoon mouth pop for pet pop-in. Listen check: "somewhat resonant" |
| RevealLegendary | 9045294353 | APMOfficial | Shooting Stars | 4.0 | 4.5 | Star-themed brass sting, known length (3 s cutscene, tail rings out under duck) |
| RevealMythic | 1839901345 | APMOfficial | Powered Up Chimes | 5.0 | 5.5 | "Outerspace fx and chimes" = 5 s mythic orbit |
| RevealSecret | 1837997313 | APMOfficial | Time Keeper 7 Second Sting | ? (name: 7 s) | 8.0 | Matches the 7.5 s blackout reveal. Fallback if the gate fails it: 9042410252 Global Bulletin Sting 6 (7.0 s) |
| EggCrack | 9113959343 | ProSoundEffects | Crack Egg Crunchy 11 | 1.1 | 1.2 | Shortest egg crack |
| SaluteClink | 9113133466 | ProSoundEffects | Anvil Hits Ringing Metal Clinks Blacksmith 4 | 0.6 | 0.7 | Shortest sharp ringing clink ("Wing Clink") |
| OverdriveStart | 9116411685 | ProSoundEffects | Magic Swoosh Fast Zooming Pass Bys 18 | 2.4 | 2.5 | Reused (LaunchWhoosh candidates): magic zoom with engine-like hum = power-up |
| EventStart | 9040476898 | APMOfficial | Early Bird - Hit1 | 2.0 | 2.5 | Bouncy, upbeat, no vocals (bright sky-sim tone) |
| MusicHub | 104439502290763 | DistrokidOfficial | Bright Heart House | ? | 180 | Bright, upbeat hub loop |
| MusicHub2 | 99028236719946 | DistrokidOfficial | Sunny Vows Dance | ? | 180 | Second hub track (playlist) |
| MusicFlight | 138889334055886 | DistrokidOfficial | Energy for Speed | ? | 180 | Energetic flight track |
| MusicFlight2 | 1836137248 | APMOfficial | Energetic FPS | ? | 180 | Second flight track (APM) |
| AmbienceHub | 9112805592 | ProSoundEffects | Jungle Birds Ambience 1 | 50.5 | 51 | Bird bed marked "Loop" in its description; low volume 0.3. Listen check: has toucan squawks |
| Fanfare | 9040476898 | (same as EventStart) | reused at pitch 0.94 | 2.64 | 2.9 | Day 12 scenes: new wings, a section's index complete. Not listened to |
| Charge | 9116411685 | (same as OverdriveStart) | reused at pitch 1.2 | ? | 2.1 | Day 12 wings scene: the cocoon charge. Not listened to |
| Whirl | 9113080773 | (same as DiveWhoosh) | reused at pitch 1.3 | ? | 1.6 | Day 12 merge scene: the pull. Not listened to |
| StormGust | 126714803062529 | self-made (tools/sfx_synth.py) | StormGust | 2.00 | 2.05 | Aeolus after-fall cutscene: the blast that knocks the player out of the sky (swell peaks at 0.2 s, deep roar, thunder rumble); also at Pitch 0.6 as a far thunder roll. Not listened to; checked by measurement |
| JarRattle | 126093720256470 | self-made (tools/sfx_synth.py) | JarRattle | 0.60 | 0.65 | Aeolus cutscene: three clay jar clinks 0.14 / 0.165 s apart, first clink at 0.5 ms so re-triggers stay tight. Not listened to |
| CorkPop | 85734663181171 | self-made (tools/sfx_synth.py) | CorkPop | 0.40 | 0.45 | Aeolus cutscene: the picked jar's cork, short squeak then a hollow pop diving 880 to 520 Hz (peak at 0.067 s). Not listened to |
| CorkSqueak | 129637096448973 | self-made (tools/sfx_synth.py) | CorkSqueak | 0.30 | 0.35 | Aeolus cutscene: the cork twisting in its neck, rubbery squeak rising 600 to 1100 Hz, no pop. Not listened to |
| WindHiss | 84516236445575 | self-made (tools/sfx_synth.py) | WindHiss | 4.00 | 4.05 | Aeolus cutscene: wind hissing out of the other jars' cracks (seamless 4 s loop, 1.5-8 kHz hiss plus a soft 1.4-1.6 kHz whistle). Not listened to |
| CloudCrackle | 96749487900186 | self-made (tools/sfx_synth.py) | CloudCrackle | 0.55 | 0.6 | Storm-cloud version of the after-fall cutscene (2026-12-20): lightning crackling in a little storm cloud, five sharp sparks with a short electric buzz over a soft rumble, first spark at 1 ms; played at Pitch 1.0 / 1.2 / 1.4 by tier. Replaces JarRattle, CorkPop and CorkSqueak (retired, ids kept above for history). Not listened to; checked by measurement |
| WorkshopForge | 9113133643 | ProSoundEffects | Anvil Hits Ringing Metal Clinks Blacksmith 8 | 0.9 | 1.0 | Wing Workshop (2026-12-20), board v2-02 "a low anvil ring + fire whoomph": the Wing Size beat's step up, an unused take of SaluteClink's anvil set at Pitch 0.7, pairs ForgeWhoomph. Not listened to |
| ForgeWhoomph | 9120010349 | ProSoundEffects | Thruster Blast 19 | 2.2 | 2.3 | Wing Workshop: "Fiery Bursts, Air Pressure, Rumbling, Hissing Decay" at Pitch 0.75 and Volume 0.3 as the forge's fire whoomph under WorkshopForge. Not listened to |
| WingGrow | 9125646918 | ProSoundEffects | Magic Whooshes Pass Bys Metallic Shimmering | 1.8 | 1.9 | Wing Workshop, board v2-02 "a stretching whoosh up into a chime": the wings swell (a LandingChime candidate). Not listened to |
| SpeedRush | 9126228457 | ProSoundEffects | Whoosh Back Zoom Swoosh Fast Camera In And Out | 1.4 | 1.5 | Wing Workshop, board v2-03 "a short rising whoosh": the speed lines stretch, Pitch 1.15 (a LaunchWhoosh candidate; LaunchWhoosh itself plays 0.45 s earlier in the beat). Not listened to |
| GlideShimmer | 9116395089 | ProSoundEffects | Magic Glows Soft Clusters Of Chiming Hits 4 | 2.9 | 3.0 | Wing Workshop, boards v2-04 / v2-05 "an airy chime that rises": the Glide beat's clock (Pitch 1.12), and at Volume 0.25 the flight's glide-out start; another take of RingChime's set. Not listened to |
| GlideWind | 84516236445575 | self-made (tools/sfx_synth.py) | WindHiss | 4.00 | 4.05 | Wing Workshop glide-out (board v2-05 "wind hush"): WindHiss's seamless loop at Pitch 0.75 and Volume 0.3 from stamina 0 to the glide's end (fades 0.4 s); replaces the WingFlapBig flap it used. Not listened to |
| FxFeatherTrail | 9118034980 | ProSoundEffects | Rake Whooshes Fast Slightly Whistling 1 | 2.3 | 2.4 | Wing Workshop effect Feather Trail: a whistling swish as the trail streams out on take-off, Pitch 1.25, Volume 0.18. Not listened to |
| FxFlapBurst | 9113702955 | ProSoundEffects | Candles Blow Out Airy Breath Exhale 2 | 0.9 | 1.0 | Wing Workshop effect Flap Burst (board v2-06 "a soft puff layer"): each puff (launch, a strong training flap), Pitch 1.3 with jitter, Volume 0.25. Not listened to |
| FxWingAura | 9116394876 | ProSoundEffects | Magic Glows Soft Clusters Of Chiming Hits 2 | 2.4 | 2.5 | Wing Workshop effect Wing Aura: a low soft glow chime as the aura comes on (switched on, unlocked), Pitch 0.75, Volume 0.2. Not listened to |
| FxHaloWake | 9116418035 | ProSoundEffects | (LandingChime) | 3.3 | 3.4 | Wing Workshop effect Halo Wake (board v2-06 "RingChime + a shimmer tail"): the falling shimmer at Pitch 1.35 and Volume 0.18 after each halo; the ring's own RingChime stays. Not listened to |
| FxMythicPlumage | 9125646705 | ProSoundEffects | Magic Whooshes Pass Bys Metallic Shimmering | 1.9 | 2.0 | Wing Workshop effect Mythic Plumage: a bright metallic shimmer as the glowing edge comes on, Pitch 1.3, Volume 0.2. Not listened to |

Rejected on purpose: anything vocal (Good Good Times, How The Story Goes), dark or gritty stings (Do Me A Solid, Intense Darkness), ambiences with dogs and cows (Birds Exterior Ambience 1-6), phone rings for RingChime, and full-length APM tracks with no listed length for the short stings (Winner, Top Prize).

Licence note: the brief lists Roblox, ProSoundEffects and APM; the coordinator's candidate filter also allows DistrokidOfficial (Roblox's licensed-music partner account). The Hub music candidates are all DistrokidOfficial; swap to APM tracks if the owner wants only the first three.

Not yet checked: real lengths (run `python tools/check_sound_lengths.py` in Studio) and how anything sounds (no one has listened).
