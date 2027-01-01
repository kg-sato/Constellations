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
| Heartbeat | 138232461248150 | our own | FilmHeart (tools/film_synth.py) | 0.6 | 1.0 | One beat at Pitch 0.8. Until 2026-12-21 it was 9113042060, Acoustic Whomps 6, all sub: silent on a phone |
| BreathIn | 9114554949 | ProSoundEffects | Gasp Deep Inhale And Exhale 4 | 1.8 | 2.0 | Day 10: the breath on waking up |
| BodyThud | 9114458645 | ProSoundEffects | Fist Hit Sofa 7 | 1.0 | 1.1 | Day 10: soft body thud under black |
| PetGreet | 9114279576 | ProSoundEffects | Electronic Beeps Alien Birds Chirps 5 | 1.2 | 1.3 | Day 10: a glittery creature chirp for a pet's greeting, pitched by its size |
| WakeChime | 9116418035 | ProSoundEffects | (LandingChime) | 3.3 | 3.4 | Day 10, reused: quiet shimmer as the eyes open |
| RingBody | 9113042060 | ProSoundEffects | Acoustic Whomps 6 | 0.9 | 0.6 | Day 11, reused: soft whomp at Pitch 1.35. Was a rock impact (9118687058), which sounded like stone |
| PickupChime | 9126073001 | ProSoundEffects | Synth Sparkle Tone High Pitch Bell Tone Ding | 1.2 | 1.3 | Bright ding |
| PickupBody | 9114458645 | ProSoundEffects | (BodyThud) | 1.0 | 0.6 | Day 11, reused: cushion pat at Pitch 1.45. Was a rock impact (9118686853) |
| CloudHit | 9114277757 | ProSoundEffects | Electric Zaps 12 | 1.1 | 1.2 | Storm cloud = electric zap, shortest of the set |
| CloudShatter | 9126229255 | ProSoundEffects | Whoosh By Fast Airy Swooshing Whipping Thuds | 1.2 | 1.3 | Reused (LaunchWhoosh candidates): airy puff for a harmless cloud bursting |
| StaminaSputter | 9120749311 | ProSoundEffects | Wind Burst Alien Vortex Blasts 8 | 2.2 | 2.3 | Reused (DiveWhoosh candidates): short growly wind bursts = wings sputtering |
| GateShatter | 9119913337 | ProSoundEffects | Taillight Break 1 | 1.4 | 1.5 | Only candidate; glass smash fits the crystal arch gates |
| DiveWhoosh | 9113080773 | ProSoundEffects | Airy Pass By Fast Breathing Rush Of Air 3 | 1.9 | 2.0 | Closest length to the 1.5 s dive |
| LandingBoom | 9113042060 | ProSoundEffects | Acoustic Whomps 6 | 0.9 | 1.4 | Day 11, reused: deep soft whomp at Pitch 0.65; pairs LandingChime. Was a rock impact (9118688017) |
| LandingChime | 9116418035 | ProSoundEffects | Magic Tone Falling Shimmer Flanged 3 | 3.3 | 3.4 | Descending twinkles as the player lands |
| RevealPop | 9120442381 | ProSoundEffects | Vocal Clicks Tongue Throat Suction Pops 9 | 1.2 | 1.3 | Reused (UIClick candidates): cartoon mouth pop for pet pop-in. Listen check: "somewhat resonant" |
| RevealLegendary | 9045294353 | APMOfficial | Shooting Stars | 4.0 | 4.5 | Star-themed brass sting, known length (3 s cutscene, tail rings out under duck) |
| RevealMythic | 1839901345 | APMOfficial | Powered Up Chimes | 5.0 | 5.5 | "Outerspace fx and chimes" = 5 s mythic orbit |
| RevealSecret | 1837997313 | APMOfficial | Time Keeper 7 Second Sting | ? (name: 7 s) | 8.0 | Matches the 7.5 s blackout reveal. Fallback if the gate fails it: 9042410252 Global Bulletin Sting 6 (7.0 s) |
| EggCrack | 9113959343 | ProSoundEffects | Crack Egg Crunchy 11 | 1.1 | 1.2 | Shortest egg crack |
| SaluteClink | 9113133466 | ProSoundEffects | Anvil Hits Ringing Metal Clinks Blacksmith 4 | 0.6 | 0.7 | Shortest sharp ringing clink ("Wing Clink") |
| PowerUp | 9116411685 | ProSoundEffects | Magic Swoosh Fast Zooming Pass Bys 18 | 2.4 | 2.5 | Reused (LaunchWhoosh candidates): magic zoom with engine-like hum = power-up |
| EventStart | 9040476898 | APMOfficial | Early Bird - Hit1 | 2.0 | 2.5 | Bouncy, upbeat, no vocals (bright sky-sim tone) |
| MusicHub | 9043322996 | APMOfficial | Imagination (The Box, Playful Pizzicato Vol. 2) | 104 | 180 | Light, happy plucked strings, piano and shakers, 123 bpm |
| MusicHub2 | 9043323481 | APMOfficial | Exploration (The Box, Playful Pizzicato Vol. 2) | 112 | 180 | Same album: playful strings and piano in D major, 112 bpm |
| MusicFlight | 1837824805 | APMOfficial | Adventure of the Skies (A) (Aaron Sapp, Epic Action & Adventure Vol. 11) | 120 | 180 | Orchestral flying adventure in G major, 120 bpm |
| MusicFlight2 | 1842036004 | APMOfficial | Sky Fortress (a) (Joseph Michael O'Brien, Action Hero) | 127 | 180 | Orchestral adventure in E major, 117 bpm |
| MusicHub3 | 1839924352 | APMOfficial | Birds Eye View a (Juice Music, Wildlife) | 165 | 180 | Playful harp and plucked strings; played from 57.5 s, after a stop in the recording. Not listened to; checked by measurement |
| MusicHub4 | 9042074537 | APMOfficial | Eden (Juice Music, Exotic Landscapes) | 98 | 180 | Peaceful plucked harp with a melody. Not listened to; checked by measurement |
| MusicStars1 | 9043541619 | APMOfficial | Fantastic Adventures (b) (KPM, Orchestral Blockbusters) | 166 | 180 | Sections 4 to 6: wondrous orchestral adventure, brass theme, strings and woodwind. Not listened to; checked by measurement |
| MusicStars2 | 1842186397 | APMOfficial | Magical Tale (KPM, Mixed Bag 2) | 153 | 180 | Sections 4 to 6: uplifting childlike celeste melody. Not listened to; checked by measurement |
| MusicSpace1 | 9042799548 | APMOfficial | Protector Of The Sky (Kosinus, Superheroes 2) | 143 | 180 | Sections 7 to 10: adventurous, optimistic, building orchestra. Not listened to; checked by measurement |
| MusicSpace2 | 9043467624 | APMOfficial | Infinite Possibility (Michael Picton) | 144 | 180 | Sections 7 to 10: uptempo, inspiring hybrid orchestra with brass, strings and drums. Not listened to; checked by measurement |
| MusicMyth1 | 9042798478 | APMOfficial | Defender Of Men (Kosinus, Superheroes 2) | 116 | 180 | Sections 11 to 13: magnificent heroic orchestra with strings, choir and piano. Not listened to; checked by measurement |
| MusicMyth2 | 9043657042 | APMOfficial | Star Chasing - Alternative Mix (Lemoncake, Rise Of Heroes) | 140 | 180 | Sections 11 to 13: soaring strings and choir with bright bells, no percussion. Not listened to; checked by measurement |
| MusicDawn1 | 9042798921 | APMOfficial | Keys To Freedom (Kosinus, Superheroes 2) | 121 | 180 | Sections 14 to 16: triumphant, grand, building orchestra; played from 27.5 s, after a dip in the recording. Not listened to; checked by measurement |
| MusicDawn2 | 9045286084 | APMOfficial | Aerial Journey (Bruton TV Series, Rhythmic Strings) | 156 | 180 | Sections 14 to 16: adventurous driving strings, uplifting orchestral melodies; played from 45.5 s, after the quiet opening. Not listened to; checked by measurement |
| AmbienceHub | 9112805592 | ProSoundEffects | Jungle Birds Ambience 1 | 50.5 | 51 | Bird bed marked "Loop" in its description; low volume 0.3. Listen check: has toucan squawks |
| Fanfare | 9040476898 | (same as EventStart) | reused at pitch 0.994 (0.94 until 2026-12-21) | 2.64 | 2.9 | Day 12 scenes: new wings, a section's index complete. Not listened to |
| Charge | 9116411685 | (same as PowerUp) | reused at pitch 1.2 | ? | 2.1 | Day 12 wings scene: the cocoon charge. Not listened to |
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

## The films (2026-12-21)

The sounds of the new cutscenes: `AudioConfig.Films`, 67 keys. Everything from the store comes from the same licence-safe creators as above and is layered while the game runs; nothing of theirs is downloaded into the repo or uploaded again. Eight sounds are our own (`tools/film_synth.py`, below). Nobody has listened to any of it. Each pick was measured instead: `tools/sound_measure.py` reads a sound's samples through Studio (`AudioPlayer:GetWaveformAsync`) and gives its length, loudness, peak, the first moment it is heard, silence at both ends and where its energy lies, and draws its spectrogram, which was looked at for every key; `tools/film_mix.py` works out each key as the game plays it, all layers with their volume, pitch, start and fades. A candidate whose picture did not match its name was thrown out (list at the end). A speech recogniser (faster-whisper) went over the music and the voices for words: it found the lyrics of both tracks rejected for singing, and no words in the 14 cues, the choirs, the beds or the creatures.

How to read the first table. The loudest 400 ms are in LUFS with the Settings sliders at their default; "on a phone" is the same without what a phone's speaker cannot play. Aims: a big hit -13 to -17, music about -19, air rushing by about -18, magic -15 to -20, bodies and cloth -20 to -25, the air of a place -26 to -29. "Attack" is the time until it is within 6 dB of the top of its first second (a hit: under 30 ms); the big moment is the point `Land` puts on the picture, else its loudest instant. Energy: under 80 Hz / to 250 Hz / to 2 kHz / above.

| Key | For | Why these | As heard: length, loudest 400 ms, the same on a phone, peak | attack, big moment | sub / low / mid / high |
|---|---|---|---|---|---|
| RiserShort | the 1.5 s climb into a hit | two builds that stop dead and a swell of tones, cut so all three end on the same 10 ms; the air opens from 2 to 8 kHz on the way up | 1.6 s, -18.1 LUFS, -18.6, -5.1 dBFS | 291 ms, 1.5 s | 34% / 4% / 43% / 18% |
| RiserLong | the 4 s climb into a payoff | two 4.00 s hard-stop builds (one gritty, one low) and a noise swell, ending together; quiet for its first second so it can start under a scene | 4.1 s, -18.6 LUFS, -19.5, -5.9 dBFS | 748 ms, 4 s | 37% / 8% / 49% / 6% |
| RiserReverse | everything sucked back into one point, 2 s | a reversed cymbal, a tonal suck and a rushing one; the brightest of the three risers (29 % over 2 kHz) | 2.5 s, -17.5 LUFS, -17.8, -5.7 dBFS | 420 ms, 2 s | 3% / 21% / 47% / 29% |
| HitSub | the low floor under every big hit | a falling boom, nearly all of it under 80 Hz, a second sub punch, and a dull stomp 20 ms later for phones, whose speakers play nothing of the first two (-31 LUFS without it); many films play this key alone | 2.6 s, -14.1 LUFS, -24.2, -1.6 dBFS | 21 ms, 0.12 s | 81% / 15% / 4% / 1% |
| HitBoom | the everyday big hit | an explosion with a tonal tail for the body, a sub drop under it, a bass hit for the edge; at full level inside 30 ms, and its tail comes round once more at 0.6 s | 5.7 s, -15.3 LUFS, -20.8, -3.0 dBFS | 0 ms, 0.61 s | 82% / 13% / 5% / 1% |
| HitBraam | the horn of doom, a reveal | three braams, all in D and entered at their attack, one of them almost all mid range so a phone hears it, and a sub drop | 5.0 s, -14.2 LUFS, -19.1, -2.3 dBFS | 19 ms, 0.56 s | 56% / 19% / 23% / 1% |
| HitMetal | the colossal hand's hammer | a ringing metallic hit, a real blacksmith's anvil slowed to 0.4 so it sounds the size of a house, echoing metal and a deep tank boom | 6.9 s, -17.0 LUFS, -18.5, -4.6 dBFS | 0 ms, 0.07 s | 33% / 28% / 37% / 3% |
| HitGlass | the sky cracking like glass | three real panes breaking, entered at the moment they burst: a sharp crack, a boom inside the glass, falling pieces | 3.6 s, -16.0 LUFS, -18.5, -0.9 dBFS | 1 ms, 0.04 s | 38% / 21% / 31% / 10% |
| HitThunder1 | near thunder, the strike itself | a real sharp strike that rolls for 6 s, entered where it strikes, and a dry synthetic crack beside it; thunders that take longer to arrive were rejected | 6.0 s, -14.5 LUFS, -16.9, -3.5 dBFS | 16 ms, 0.31 s | 24% / 36% / 33% / 7% |
| HitThunder2 | a second strike that does not sound like the first | another take of the same storm, darker, entered where it strikes, with another crack beside it | 5.0 s, -16.8 LUFS, -18.6, -4.7 dBFS | 16 ms, 0.56 s | 24% / 43% / 29% / 4% |
| HitCrater | a body or a gift the size of a house hitting the ground | a rock impact entered at its attack, earthquake debris, rocks tumbling and a sub drop | 4.9 s, -14.3 LUFS, -17.4, -3.1 dBFS | 5 ms, 0.05 s | 67% / 16% / 12% / 4% |
| HitMagic | a burst of light | two magic bursts 90 ms apart and a cloud of soft chimes over 2 kHz that hangs for 3 s | 4.5 s, -14.8 LUFS, -17.8, -2.9 dBFS | 8 ms, 0.02 s | 23% / 31% / 19% / 27% |
| Whack | a body blow, on top of HitBoom | a hard boxing hit, a slap, a stamp and a wet punch cut to land on the same 10 ms; 5 dB louder than HitBoom over 300 Hz, so the blow is heard through the boom | 0.7 s, -20.2 LUFS, -22.0, -0.5 dBFS | 7 ms, 0.02 s | 31% / 21% / 39% / 8% |
| WhooshFast | a fast move past the lens | a swish that peaks at 0.15 s, a whipping thud under it and a thin slice of air on top | 1.8 s, -19.1 LUFS, -19.7, -5.7 dBFS | 66 ms, 0.15 s | 7% / 8% / 76% / 10% |
| WhooshBig | a whole wing or the camera sweeping past | a 2 s sweep, a sub pass and a jet for the air; its pass comes at 0.85 s | 3.9 s, -17.5 LUFS, -21.7, -5.3 dBFS | 520 ms, 0.85 s | 55% / 28% / 12% / 6% |
| WhooshLow | weight moving, more felt than heard | two deep whooshes, 80 % under 80 Hz; its pass comes at 0.55 s | 3.5 s, -18.9 LUFS, -25.7, -6.1 dBFS | 216 ms, 0.55 s | 80% / 12% / 7% / 1% |
| WhooshBy | something crossing from one side to the other | a Doppler pass with a crackle and a heavy air mass under it; it passes at 0.36 s | 2.0 s, -18.8 LUFS, -21.5, -6.8 dBFS | 278 ms, 0.36 s | 13% / 54% / 18% / 15% |
| WhipPan | the camera whipping round, under half a second | a sword swish for the snap and a quick airy slice | 0.4 s, -22.5 LUFS, -22.6, -7.8 dBFS | 43 ms, 0.07 s | 19% / 0% / 44% / 36% |
| MonsterGrowl | the storm monster, before it is seen | a lion's guttural rumble slowed to 0.75, a goliath's throat and a deep throaty growl; 20 % sits over 250 Hz so a phone still growls | 3.7 s, -18.1 LUFS, -22.7, -3.9 dBFS | 191 ms, 1.32 s | 43% / 36% / 20% / 1% |
| MonsterRoar | the storm monster's roar | a lion's angry roar slowed to 0.55, a giant monster's, a mix of animals and a thunder that has a roar in it; full after a tenth of a second, as fast as the mouth opens, and lasts 6 s | 6.4 s, -13.1 LUFS, -16.0, -2.5 dBFS | 100 ms, 0.30 s | 17% / 41% / 37% / 4% |
| MonsterBreath | its breathing in the dark | a deep monster breathing in and out twice, slowed to 0.8, with a wind on the first breath | 6.5 s, -19.8 LUFS, -24.0, -6.4 dBFS | 586 ms, 3.46 s | 27% / 25% / 48% / 0% |
| PetYelp | a pet startled or carried off | a coyote's short yelp and the start of its whimper, sped up to the size of a puppy; the store's safe creators have no puppy, and this is the only real dog's voice among them that yelps | 0.8 s, -17.9 LUFS, -17.9, -6.6 dBFS | 58 ms, 0.08 s | 0% / 0% / 89% / 11% |
| PetJoy | the pet's happy greeting after a rescue | a guinea pig's climbing squeal, the one they are known for when they are excited, twice and slowed a little so that it is not shrill, and a creature's purr that rolls up after it | 1.5 s, -21.5 LUFS, -21.5, -11.9 dBFS | 172 ms, 0.59 s | 0% / 0% / 89% / 11% |
| SpiritCall | the giant spirit in the Secret world calling | a contrabass clarinet that imitates a whale, played very low, a dark sting called Whale Song and an eerie breath behind them | 6.1 s, -19.6 LUFS, -20.9, -7.7 dBFS | 164 ms, 0.82 s | 26% / 7% / 65% / 2% |
| FeatherFlutter | feathers and small wings close to the lens | a few quick flaps, a magical flutter and a rustle | 2.0 s, -24.7 LUFS, -26.6, -9.1 dBFS | 79 ms, 0.27 s | 23% / 31% / 24% / 22% |
| WingUnfurl | a pair of wings opening | a parachute filling (its snap lands at 0.5 s), a sheet of cloth pulled fast and a cape | 2.1 s, -18.1 LUFS, -22.0, -4.2 dBFS | 445 ms, 0.5 s | 51% / 23% / 21% / 6% |
| WingSlam | one enormous wing beat | three heavy flaps on the same instant, 88 % of it under 250 Hz | 1.2 s, -19.4 LUFS, -25.1, -2.2 dBFS | 31 ms, 0.08 s | 52% / 36% / 12% / 0% |
| ClothRush | clothes and wings tearing in the wind | a flag in a hard wind and a lighter one over it, 3 s | 3.0 s, -25.2 LUFS, -28.4, -8.0 dBFS | 61 ms, 0.55 s | 4% / 32% / 48% / 16% |
| RockDebris | rubble raining down after a hit | falling debris, a slide of mud and stones and breaking shale; the first stone hits in 3 ms | 4.0 s, -22.7 LUFS, -23.7, -4.4 dBFS | 5 ms, 0.02 s | 7% / 26% / 44% / 23% |
| ChainRattle | the forge's great chains | heavy chain on metal slowed to 0.75, so its links sound thick | 3.9 s, -20.3 LUFS, -20.3, -9.5 dBFS | 19 ms, 1.18 s | 0% / 0% / 32% / 67% |
| MoltenPour | molten metal running into the mould | burbling liquid from a smelting works, a lava fire's rumble and a searing burst where it hits the mould; a "farty" lava sound was thrown out | 4.5 s, -20.1 LUFS, -22.3, -8.1 dBFS | 125 ms, 0.59 s | 21% / 34% / 42% / 4% |
| StoneRise | a stone hand or a stair rising out of the ground | a block dragged over stone slowed to 0.62, an avalanche's rumble and a deep grind, 7 s | 7.1 s, -18.7 LUFS, -27.3, -6.6 dBFS | 456 ms, 0.69 s | 36% / 51% / 13% / 0% |
| BedStorm | inside the storm | an even deep roar, churning cloud rumble, a swirling wind slowed to 0.8 and a low howl; no thunder of its own, so it never strikes at the wrong moment | 36.9 s (loop), -25.9 LUFS, -33.2, -10.5 dBFS | 1043 ms, 35.60 s | 50% / 35% / 15% / 0% |
| BedSky | high open air | a desert wind with soft whistling gusts, a breath of moving air and a light swirl over it | 83.2 s (loop), -27.8 LUFS, -29.7, -14.0 dBFS | 1083 ms, 7.57 s | 7% / 42% / 46% / 6% |
| BedForge | the forge under the volcano | a lava fire's rumble, kerosene flames and the burble of a smelting works | 40.0 s (loop), -27.4 LUFS, -33.5, -13.4 dBFS | 146 ms, 9.25 s | 28% / 44% / 28% / 0% |
| BedTemple | Olympus, holy places | a choir pad and high voices, both tuned to fit our choir and bells in D, over a deep hall rumble | 43.1 s (loop), -29.4 LUFS, -30.3, -15.6 dBFS | 305 ms, 15.58 s | 33% / 11% / 51% / 4% |
| BedVoid | outer space, the Secret world's black | a hollow drone, eerie far voices and a dark airy wind | 76.8 s (loop), -28.7 LUFS, -32.8, -12.7 dBFS | 2099 ms, 46.14 s | 63% / 25% / 12% / 0% |
| RainLoop | heavy rain round the camera | bright heavy rain over rain on water; both are even to 1.6 dB, so the loop has no swells | 40.0 s (loop), -27.5 LUFS, -28.5, -12.3 dBFS | 57 ms, 38.26 s | 0% / 23% / 51% / 26% |
| EmbersLoop | a fire close by, embers in the air | a crackling camp fire and a soft flutter of flames | 134.0 s (loop), -28.0 LUFS, -30.2, -12.6 dBFS | 312 ms, 10.35 s | 50% / 34% / 8% / 8% |
| TornadoLoop | a turning column of wind or light | huge passes that swing by every 4 to 5 s, airy swells and our own turning wind (0.65 dB and no click at its seam) | 21.1 s (loop), -20.4 LUFS, -24.5, -8.8 dBFS | 262 ms, 1.35 s | 21% / 44% / 34% / 1% |
| CueCalm | calm skies, the flight before the storm, the mothership's light | lush, emotive strings (its description); they hold back until 93.8 s of the track and open into a wide A major chord, steady after it, so it can sit under a whole shot | 25.6 s, -21.4 LUFS, -23.7, -9.6 dBFS | 147 ms, 0.35 s | 30% / 26% / 41% / 3% |
| CueDread | something huge is in the clouds | dark sustained tones around C minor; down at once, a dip 3 s in (the face), then a swell to its top 7 to 10 s in, where the monster roars | 20.1 s, -19.6 LUFS, -23.3, -9.8 dBFS | 67 ms, 7.1 s | 4% / 38% / 57% / 1% |
| CueChase | the dive, the hand, the fall | menacing synth, powerful percussion, tense brass and driving strings (its description), in D minor; full from the first tenth of a second and even for 31 s, so it can be cut anywhere | 32.2 s, -17.6 LUFS, -20.4, -6.4 dBFS | 22 ms, 0.05 s | 32% / 24% / 42% / 2% |
| CueAftermath | after the fall: hurt, but not alone | lush, tender strings (its description) in G major, with nothing under 80 Hz after a minute of thunder | 26.3 s, -20.3 LUFS, -25.6, -10.9 dBFS | 221 ms, 1.3 s | 0% / 52% / 47% / 1% |
| CueForge | the wing upgrade in the colossal forge | drums at 75 beats a minute, slowed to 66.7: one beat every 0.9 s, which is the time between the hammer's three blows, and the full band enters on the first blow | 156.3 s, -20.1 LUFS, -21.0, -8.4 dBFS | 62 ms, 0.08 s | 34% / 31% / 34% / 1% |
| CueHero | a hero's entrance; in the fall film, the moment the pets are free | D major; a short pickup, then full level 0.17 s in | 27.1 s, -18.9 LUFS, -22.5, -8.1 dBFS | 143 ms, 0.17 s | 41% / 27% / 29% / 4% |
| CueWonder | a new pet's world, the Hall of Souls, a new horizon | 6.5 s of single high twinkling notes, then the full range of an orchestra, then the wide chord 10.7 s in, which falls on the moment the picture opens | 18.5 s, -19.8 LUFS, -20.8, -10.3 dBFS | 70 ms, 0.15 s | 3% / 14% / 81% / 2% |
| CueMagic | the Uncommon reveal, all of it (owner, 2026-12-27: "Remove the ... tribal music make it more magical and less creepy") | nine seconds of celeste bells alone, then plucked low strings under the same tune; E minor, no drum; the hub's MusicStars2 from its beginning. Not listened to; checked by measurement | 96 s, middle -25.6 LUFS as CueWonder (-25.4) | 64 ms, 9 s | 4% / 11% / 83% / 2% |
| CueEpic | the sun opens, the world tree, the first big flight | a build of 40 s, a sweep and a moment of nothing, then everything at once; lowered a semitone into D minor to agree with the horns and risers | 41.5 s, -18.7 LUFS, -22.4, -7.1 dBFS | 30 ms, 0.26 s | 47% / 27% / 25% / 1% |
| CueLegendary | Olympus, the star that bursts | choir and no drums, Viking myths and sagas (its description); A major that opens into D major exactly on the payoff | 23.2 s, -18.9 LUFS, -19.8, -8.0 dBFS | 32 ms, 0.08 s | 9% / 17% / 72% / 3% |
| CueMythic | the eclipse, the clock of ages | 24 s of quiet tension, 12 dB down, then full level in one step; D minor | 26.0 s, -18.3 LUFS, -20.8, -5.1 dBFS | 97 ms, 0.3 s | 48% / 20% / 30% / 2% |
| CueSecret | the broken sky, the spirit | choral textures over low drones and thumps (its description): the voices alone, then the drone and a deep thump come in under them; raised a semitone to D minor | 72.1 s, -18.0 LUFS, -18.2, -8.4 dBFS | 105 ms, 0.09 s | 24% / 9% / 65% / 2% |
| CueFusion | many pets become one, the diamond | the brightest of the cues (8 % over 2 kHz) and full level from its payoff to its end | 16.9 s, -19.1 LUFS, -20.7, -7.8 dBFS | 51 ms, 0.6 s | 10% / 14% / 68% / 8% |
| CueGift | a gift falls from the sky and opens | D major, a run of rising notes that lands on the opening | 27.0 s, -19.7 LUFS, -24.0, -8.3 dBFS | 57 ms, 0.07 s | 58% / 22% / 19% / 1% |
| CueHome | coming home, the pets run up | D major, a melody over short plucked-looking notes, almost nothing under 80 Hz | 130.0 s, -20.1 LUFS, -20.4, -11.4 dBFS | 33 ms, 0.1 s | 5% / 16% / 79% / 0% |
| RibbonUnwrap | the giant gift's ribbon pulled off | a sheet pulled fast for the silk, then tissue paper | 2.7 s, -22.4 LUFS, -22.8, -9.3 dBFS | 22 ms, 0.71 s | 0% / 10% / 52% / 37% |
| GiftFall | a gift falling like a meteor | a fiery comet, a booming blast played backwards and a fireball that all grow for 3 s and stop where HitCrater takes over | 3.0 s, -16.0 LUFS, -18.7, -2.5 dBFS | 663 ms, 3 s | 52% / 24% / 22% / 2% |
| CrowdPets | the pets in the pen running to meet the new one | guinea pigs squealing one after the other, the same again lower, one long squeal and parakeets | 3.0 s, -21.7 LUFS, -21.7, -9.3 dBFS | 212 ms, 2.65 s | 0% / 0% / 44% / 56% |
| SparkleRise | light and stars climbing | our own run of 46 tiny bells climbing three octaves (tops out at 1.5 s) over a real shimmer of chimes | 4.3 s, -19.5 LUFS, -19.5, -7.4 dBFS | 1007 ms, 1.48 s | 0% / 0% / 22% / 78% |
| ChoirHit | the choir's shout on a payoff | an orchestra and choir stab in D, a short choir shout, a second choir chord and a sung chord that rings on for 4 s | 5.5 s, -15.7 LUFS, -16.9, -3.7 dBFS | 24 ms, 0.31 s | 26% / 11% / 60% / 4% |
| ChoirSwell | a choir swelling as something holy opens | a sung chord in D that is there at once and a silent prayer that rises for 3 s, tuned to D | 7.4 s, -18.1 LUFS, -19.1, -7.3 dBFS | 607 ms, 3.10 s | 15% / 6% / 78% / 1% |
| HarpGliss | a harp swept from low to high | our own: 29 strings in D lydian in 1.2 s; every harp in the store plays a phrase, none a glissando | 3.2 s, -19.9 LUFS, -20.1, -8.2 dBFS | 301 ms, 0.62 s | 0% / 14% / 75% / 11% |
| BellToll | a cathedral bell, one stroke | our own bell (its low hum on D2 is what makes it huge) with two real bells on top, tuned to it | 7.0 s, -17.5 LUFS, -20.7, -5.1 dBFS | 0 ms, 0.04 s | 29% / 17% / 52% / 1% |
| CrystalRing | one clear glass note | our own glass on a pure D6 with a real glass, tuned to it; the storm's knocks play it as a melody, so its pitch had to be exact | 3.4 s, -18.6 LUFS, -18.6, -8.8 dBFS | 0 ms, 0.01 s | 5% / 0% / 73% / 22% |
| TimeStop | time grinding to a halt | our own clockwork slowing to nothing in 1.15 s with a thud where it stops, and an energy wave slowing with it; heard through a held breath | 2.7 s, -16.2 LUFS, -21.7, -3.8 dBFS | 43 ms, 0.25 s | 51% / 37% / 11% / 0% |
| TimeResume | time slamming forward again | our own clockwork spinning up in 0.3 s into a slam, a swish and a boom behind it | 4.3 s, -14.5 LUFS, -19.1, -1.4 dBFS | 294 ms, 0.3 s | 66% / 20% / 11% / 3% |
| FireWings | two wings of fire opening | a burst of kerosene slowed to 0.7, two torch blasts a third of a second apart and a fireball that burns on | 3.8 s, -17.2 LUFS, -21.2, -3.9 dBFS | 38 ms, 0.14 s | 53% / 29% / 16% / 2% |

Every part of every key:
| Key | Part | Asset id | Creator | Name | Asset length | How it plays |
|---|---|---|---|---|---|---|
| RiserShort | 1 | 1837834284 | APMOfficial | REVERSE HARD STOP-Noise Build 06 | 4.0 s | volume 0.45, from 2.5 s |
| RiserShort | 2 | 9043343896 | APMOfficial | REVERSE NOISE HARD END 17 | 2.1 s | volume 0.8, from 0.56 s |
| RiserShort | 3 | 9046338511 | APMOfficial | Smoldering Fate Swell | 3.1 s | volume 0.7, from 0.081 s, for 1.5 s |
| RiserLong | 1 | 1837834390 | APMOfficial | REVERSE HARD STOP-Gritty Build 03 | 4.0 s | volume 0.4 |
| RiserLong | 2 | 1837834284 | APMOfficial | REVERSE HARD STOP-Noise Build 06 | 4.0 s | volume 0.4 |
| RiserLong | 3 | 9043343295 | APMOfficial | REVERSE NOISE HARD END 09 | 4.1 s | volume 0.6, from 0.051 s |
| RiserReverse | 1 | 9125626856 | ProSoundEffects | Light Cone Suck Synth And Reverse Cymbal Bui | 3.1 s | volume 0.45, from 1.068 s |
| RiserReverse | 2 | 1843029045 | APMOfficial | Cymbal Reverser (Alternate Version) | 5.5 s | volume 0.9, from 3.178 s |
| RiserReverse | 3 | 9118159373 | ProSoundEffects | Reverse Suck 1 | 3.2 s | volume 0.6, from 0.774 s |
| HitSub | 1 | 1843027363 | APMOfficial | Down The Middle | 4.4 s | volume 0.5, for 2.6 s |
| HitSub | 2 | 100032818568787 | APMOfficial | Boom Sub Punch | 5.2 s | volume 0.48, from 0.222 s, for 2 s |
| HitSub | 3 | 9125965053 | ProSoundEffects | Snow Impact Big Hits Semi- Deep Stomping Jum | 0.8 s | volume 1.4, after 0.02 s, from 0.095 s, for 0.4 s |
| HitBoom | 1 | 9126102402 | ProSoundEffects | Time Warp Big Explosion Blast Boom Tonal Tai | 5.7 s | volume 0.62 |
| HitBoom | 2 | 1843023298 | APMOfficial | Decibel Killer | 4.9 s | volume 0.38 |
| HitBoom | 3 | 1837829309 | APMOfficial | HIT-Bass Hit 06 | 5.5 s | volume 0.35 |
| HitBraam | 1 | 96452453858384 | APMOfficial | Vicious Hades Braam | 10.7 s | volume 0.6, from 0.016 s, for 5 s |
| HitBraam | 2 | 132341177310178 | APMOfficial | Steel Legion Braam | 9.5 s | volume 0.22, from 0.055 s, for 4 s |
| HitBraam | 3 | 99314407106997 | APMOfficial | Electric Gorgon Braam | 9.8 s | volume 0.45, from 0.155 s, for 4 s |
| HitBraam | 4 | 1843023298 | APMOfficial | Decibel Killer | 4.9 s | volume 0.2, for 4 s |
| HitMetal | 1 | 1837829481 | APMOfficial | HIT-Metallic Ring Hit 10 | 6.9 s | volume 0.44 |
| HitMetal | 2 | 9113445305 | ProSoundEffects | Blacksmith Anvil Hammer Hits 1 | 1.4 s | volume 0.88, pitch 0.4 |
| HitMetal | 3 | 9114225758 | ProSoundEffects | Echoing Metal Bangs 5 | 6.2 s | volume 0.53, from 0.298 s, for 4 s |
| HitMetal | 4 | 9116892160 | ProSoundEffects | Metal Tank Impact Deep Metallic Boom 1 | 7.1 s | volume 0.31, from 0.7 s, for 3.5 s |
| HitGlass | 1 | 9118763343 | ProSoundEffects | Safety Glass 4 | 4.3 s | volume 0.44, from 0.716 s |
| HitGlass | 2 | 9114590297 | ProSoundEffects | Glass Break 1 | 3.4 s | volume 0.7, from 0.776 s |
| HitGlass | 3 | 9114589178 | ProSoundEffects | Glass Boom 6 | 3.8 s | volume 0.6, from 0.511 s |
| HitThunder1 | 1 | 9120021540 | ProSoundEffects | Thunder Sharp Booming Strikes Rumbling 1 | 12.9 s | volume 1.21, from 0.1 s, for 6 s |
| HitThunder1 | 2 | 9126083117 | ProSoundEffects | Synth Thunder Cracks Individual Explosion Bo | 10.2 s | volume 0.83, from 0.08 s, for 3 s |
| HitThunder2 | 1 | 9120021794 | ProSoundEffects | Thunder Sharp Booming Strikes Rumbling 4 | 10.8 s | volume 1.21, from 0.31 s, for 5 s |
| HitThunder2 | 2 | 9126082854 | ProSoundEffects | Synth Thunder Cracks Individual Explosion Bo | 5.1 s | volume 1.06, from 0.12 s |
| HitCrater | 1 | 9118614717 | ProSoundEffects | Rock Impact 30 | 3.0 s | volume 0.81, from 0.093 s |
| HitCrater | 2 | 9114221261 | ProSoundEffects | Earthquake Debris 3 | 4.3 s | volume 1.21, from 0.05 s |
| HitCrater | 3 | 9113220677 | ProSoundEffects | Avalanche Rocky Destruction 3 | 3.2 s | volume 0.94, from 0.15 s |
| HitCrater | 4 | 1843023298 | APMOfficial | Decibel Killer | 4.9 s | volume 0.38 |
| HitMagic | 1 | 9116384485 | ProSoundEffects | Magic Burst 1 | 3.2 s | volume 0.81, from 0.108 s |
| HitMagic | 2 | 9116384473 | ProSoundEffects | Magic Burst 2 | 3.2 s | volume 0.47, after 0.09 s, from 0.24 s |
| HitMagic | 3 | 9116395085 | ProSoundEffects | Magic Glows Soft Clusters Of Chiming Hits 5 | 4.5 s | volume 5.4 |
| Whack | 1 | 9113564874 | ProSoundEffects | Boxing Hits 6 | 0.7 s | volume 0.7, from 0.034 s |
| Whack | 2 | 9113513328 | ProSoundEffects | Body Hit Slaps 18 | 1.1 s | volume 1.7, from 0.376 s, for 0.3 s |
| Whack | 3 | 9125965053 | ProSoundEffects | Snow Impact Big Hits Semi- Deep Stomping Jum | 0.8 s | volume 1.4, from 0.095 s, for 0.3 s |
| Whack | 4 | 9126198627 | ProSoundEffects | Water Punch Sloppy Punch Into Body Underwate | 1.1 s | volume 1.8, from 0.12 s, for 0.4 s |
| WhooshFast | 1 | 9120716440 | ProSoundEffects | Whoosh Fast Swish By 4 | 1.9 s | volume 0.6, from 0.13 s |
| WhooshFast | 2 | 9126229488 | ProSoundEffects | Whoosh By Fast Airy Swooshing Whipping Thuds | 1.3 s | volume 0.33, from 0.09 s |
| WhooshFast | 3 | 9120704978 | ProSoundEffects | Whooshes Fast Wipes Quick Airy Slices 3 | 0.4 s | volume 2, from 0.01 s |
| WhooshBig | 1 | 9040280289 | APMOfficial | Sweeping Aperture | 4.1 s | volume 0.42, from 0.22 s |
| WhooshBig | 2 | 1837068165 | APMOfficial | Ultra Pursuit | 4.4 s | volume 0.45, from 0.5 s |
| WhooshBig | 3 | 9114888034 | ProSoundEffects | Jet Pass By 1 | 2.5 s | volume 0.4, after 0.1 s, from 0.2 s |
| WhooshLow | 1 | 9120704346 | ProSoundEffects | Whoosh Deep Booming Blast Reversed At Tail 1 | 3.1 s | volume 0.48, from 0.08 s |
| WhooshLow | 2 | 107073250463751 | APMOfficial | Whoosh Heavy Low | 3.5 s | volume 0.42, from 0.03 s |
| WhooshBy | 1 | 9114159112 | ProSoundEffects | Doppler Whooshes Crackly Airy Bursts 2 | 2.1 s | volume 0.64, from 0.14 s |
| WhooshBy | 2 | 9126231262 | ProSoundEffects | Whoosh Bys Air Mass Pass Bys Vehicle Passing | 3.1 s | volume 1.27, from 1.45 s, for 1.4 s |
| WhipPan | 1 | 9126013382 | ProSoundEffects | Swish Med High End Sharp Swords Fast Punches | 0.5 s | volume 0.85, from 0.05 s |
| WhipPan | 2 | 9120704522 | ProSoundEffects | Whooshes Fast Wipes Quick Airy Slices 3 | 0.4 s | volume 2.54, from 0.02 s |
| MonsterGrowl | 1 | 9125470377 | ProSoundEffects | Creature Growls Lion Deep Guttural Rumbling | 2.3 s | volume 1.12, pitch 0.75, from 0.02 s |
| MonsterGrowl | 2 | 9114628620 | ProSoundEffects | Goliath Vocal Deep Growling Voice 21 | 2.3 s | volume 1.05, pitch 0.85 |
| MonsterGrowl | 3 | 9113985445 | ProSoundEffects | Creature Roar Constant Deep Throaty Growls 2 | 2.7 s | volume 1.82, pitch 0.7, from 0.1 s |
| MonsterRoar | 1 | 9116302511 | ProSoundEffects | Lion Roar Short Blast Attack Angry Sharp 4 | 1.6 s | volume 1.05, pitch 0.55, from 0.06 s |
| MonsterRoar | 2 | 9113987603 | ProSoundEffects | Creature Vocal Giant Crab Monster Roars 1 | 6.2 s | volume 0.95, pitch 0.8, from 0.6 s, for 4.5 s |
| MonsterRoar | 3 | 9113985604 | ProSoundEffects | Creature Roar Mix Of Animals Gate Creaks 1 | 3.3 s | volume 1.05, pitch 0.6, from 0.06 s |
| MonsterRoar | 4 | 9120030507 | ProSoundEffects | Thunder With Lion Roar Searing Blast 4 | 5.4 s | volume 1.4, pitch 0.8, from 0.27 s |
| MonsterBreath | 1 | 9113984056 | ProSoundEffects | Creature Mix Weird Deep Monster Breathing 3 | 5.3 s | volume 5.85, pitch 0.8, from 0.15 s |
| MonsterBreath | 2 | 9125357316 | ProSoundEffects | Airy Whoosh Bys Deep Windy Hum Light Rumble | 2.7 s | volume 1.95, from 0.3 s |
| PetYelp | 1 | 9113952398 | ProSoundEffects | Coyote Cu Whimpering Yelping Crying 14 | 3.2 s | volume 5.2, pitch 1.9, from 0.27 s, for 0.15 s |
| PetYelp | 2 | 9113952398 | ProSoundEffects | Coyote Cu Whimpering Yelping Crying 14 | 3.2 s | volume 3, pitch 1.75, after 0.19 s, from 0.56 s, for 0.6 s |
| PetJoy | 1 | 9114684818 | ProSoundEffects | Guinea Pig 5 | 3.0 s | volume 1, pitch 0.7, from 0.36 s, for 0.62 s |
| PetJoy | 2 | 9114684818 | ProSoundEffects | Guinea Pig 5 | 3.0 s | volume 0.85, pitch 0.8, after 0.46 s, from 1.14 s, for 0.5 s |
| PetJoy | 3 | 9113984347 | ProSoundEffects | Creature Purring 2 | 1.6 s | volume 1.2, pitch 1.35, after 0.85 s, from 0.17 s |
| SpiritCall | 1 | 9113907064 | ProSoundEffects | Contrabass Clarinet Simulated Whale Sounds 3 | 6.6 s | volume 1.1, pitch 0.55, from 1.1 s, for 5.6 s |
| SpiritCall | 2 | 9042735551 | APMOfficial | Whale Song (sting) | 4.3 s | volume 1.3, pitch 0.8, from 0.15 s |
| SpiritCall | 3 | 9113802327 | ProSoundEffects | Choral Wind Exhale Breath Eerie 4 | 4.5 s | volume 2, pitch 0.7, after 0.2 s, from 0.35 s |
| FeatherFlutter | 1 | 9120769684 | ProSoundEffects | Wing Flaps 3 | 2.7 s | volume 0.6, pitch 1.1, from 0.5 s, for 1.4 s |
| FeatherFlutter | 2 | 9116380049 | ProSoundEffects | Magical Wing Flutter 2 | 3.3 s | volume 5, from 0.52 s, for 2 s |
| FeatherFlutter | 3 | 9113993321 | ProSoundEffects | Creature Wings 2 | 3.4 s | volume 0.5, from 0.55 s, for 0.8 s |
| WingUnfurl | 1 | 9117235622 | ProSoundEffects | Parachute Blossom 13 | 2.6 s | volume 0.8, from 0.53 s |
| WingUnfurl | 2 | 9119069259 | ProSoundEffects | Sheet Zuzz 1 | 1.5 s | volume 5, from 0.02 s |
| WingUnfurl | 3 | 9113716768 | ProSoundEffects | Cape Flap Parachute Movement 3 | 2.2 s | volume 1, after 0.2 s, from 0.3 s, for 0.6 s |
| WingSlam | 1 | 9120772394 | ProSoundEffects | Wing Flaps 6 | 3.4 s | volume 0.38, from 0.16 s, for 1.2 s |
| WingSlam | 2 | 9120773590 | ProSoundEffects | Wing Flaps 8 | 3.4 s | volume 0.3, from 0.09 s, for 0.6 s |
| WingSlam | 3 | 9120776257 | ProSoundEffects | Wing Flaps 26 | 1.7 s | volume 1.2, from 0.18 s, for 0.45 s |
| ClothRush | 1 | 9114461836 | ProSoundEffects | Flag Flap Pitched Down 1 | 3.6 s | volume 0.8, pitch 1.25, from 0.5 s |
| ClothRush | 2 | 9114461312 | ProSoundEffects | Flag Flapping 4 | 3.6 s | volume 6, from 0.3 s, for 3 s |
| RockDebris | 1 | 9114034463 | ProSoundEffects | Debris Rain 2 | 3.9 s | volume 0.7, from 0.69 s |
| RockDebris | 2 | 9118657619 | ProSoundEffects | Rock Mud Slide Avalanche- Like Bursts 2 | 4.3 s | volume 0.8, from 0.25 s |
| RockDebris | 3 | 9119049816 | ProSoundEffects | Shale Break Low End Crackling Rock 2 | 2.7 s | volume 0.8, pitch 0.8, from 0.062 s |
| ChainRattle | 1 | 9114793035 | ProSoundEffects | Heavy Chain Movement Aluminum Ladder 5 | 2.9 s | volume 0.45, pitch 0.75, from 0.07 s |
| ChainRattle | 2 | 9113764229 | ProSoundEffects | Chains And Metal Impacts 2 | 2.4 s | volume 0.12, pitch 0.6, from 0.07 s |
| MoltenPour | 1 | 9116316301 | ProSoundEffects | Liquid Flowing Burbling Swooshing Whisps 1 | 13.5 s | volume 2, for 4.5 s |
| MoltenPour | 2 | 9118884046 | ProSoundEffects | Searing Bursts 5 | 2.5 s | volume 0.4, from 0.5 s |
| MoltenPour | 3 | 9112822943 | ProSoundEffects | Lava Fire Deep Rumbling 2 | 42.0 s | volume 0.5, pitch 1.2, from 6 s, for 4.5 s |
| StoneRise | 1 | 9113807062 | ProSoundEffects | Cinder Block Slide On Stone Surface Course 2 | 4.7 s | volume 0.9, pitch 0.62, from 0.33 s |
| StoneRise | 2 | 9113223222 | ProSoundEffects | Avalanche Rumble 15 | 6.1 s | volume 2 |
| StoneRise | 3 | 9118667548 | ProSoundEffects | Rock Scrape Deep Grinding Impacts 25 | 4.0 s | volume 1.4, pitch 0.8, after 0.3 s, from 0.45 s |
| BedStorm | 1 | 9118748093 | ProSoundEffects | Rumble Constant Roar Energy Building 2 | 35.2 s | volume 1.2 |
| BedStorm | 2 | 9125443951 | ProSoundEffects | Clouds Swirl Swirling Steamy Rumble Churning | 36.0 s | volume 1 |
| BedStorm | 3 | 9119462099 | ProSoundEffects | Spiraling Wind Data Tunnel Travelling 1 | 18.0 s | volume 1, pitch 0.8 |
| BedStorm | 4 | 9113286969 | ProSoundEffects | Barstow Wind Light Blustery Low Howl 2 | 37.0 s | volume 7, pitch 0.82, from 3 s, until 33.254 s |
| BedSky | 1 | 9114057128 | ProSoundEffects | Desert Wind Whistley Light Gusts 2 | 92.0 s | volume 9, from 8 s, until 91.229 s |
| BedSky | 2 | 9125728315 | ProSoundEffects | Phasey Flying Constant Pink Noise In And Out | 47.5 s | volume 0.13, pitch 0.6 |
| BedSky | 3 | 9119462099 | ProSoundEffects | Spiraling Wind Data Tunnel Travelling 1 | 18.0 s | volume 0.45, pitch 1.15 |
| BedForge | 1 | 9112822943 | ProSoundEffects | Lava Fire Deep Rumbling 2 | 42.0 s | volume 0.25 |
| BedForge | 2 | 9112780561 | ProSoundEffects | Fire Whoosh 1 | 49.0 s | volume 1.6 |
| BedForge | 3 | 9116316315 | ProSoundEffects | Liquid Flowing Burbling Swooshing Whisps 2 | 16.5 s | volume 0.65, pitch 0.8 |
| BedTemple | 1 | 9114792221 | ProSoundEffects | Heavenly Presence Thick Melodic Choir Pad 4 | 52.3 s | volume 0.5, pitch 0.927 |
| BedTemple | 2 | 9125601729 | ProSoundEffects | Heavenly Chorus High Pitch Pad Of Voices Con | 27.2 s | volume 0.14, pitch 0.875 |
| BedTemple | 3 | 9112795571 | ProSoundEffects | Hollow Rumble 2 | 76.8 s | volume 0.6 |
| BedVoid | 1 | 9112795571 | ProSoundEffects | Hollow Rumble 2 | 76.8 s | volume 0.8 |
| BedVoid | 2 | 9125440167 | ProSoundEffects | Choral Drone Eerie Tones Hollow Reverberant | 47.1 s | volume 0.8, from 0.5 s, until 41.064 s |
| BedVoid | 3 | 9119392620 | ProSoundEffects | Space Presence 2 | 46.7 s | volume 1.1 |
| RainLoop | 1 | 9112793875 | ProSoundEffects | Heavy Rain 3 | 67.2 s | volume 2.2 |
| RainLoop | 2 | 9112855479 | ProSoundEffects | Rain On Water 3 | 47.2 s | volume 1.2 |
| EmbersLoop | 1 | 84505057446001 | DistrokidOfficial | Knisterndes Lagerfeuer | 140.1 s | volume 2.2, from 3 s, until 136.966 s |
| EmbersLoop | 2 | 9112780561 | ProSoundEffects | Fire Whoosh 1 | 49.0 s | volume 0.8 |
| TornadoLoop | 1 | 9126232239 | ProSoundEffects | Whoosh Phased Constant Flanging Fiery Pass B | 24.6 s | volume 0.5, from 1.3 s, until 22.439 s |
| TornadoLoop | 2 | 9125742111 | ProSoundEffects | Plasma Trails Constant Airy Whooshing Windy | 18.0 s | volume 0.8, from 0.2 s, until 16.948 s |
| TornadoLoop | 3 | 118622078248534 | our own (tools/film_synth.py) | FilmTornado | 8.0 s | volume 0.3 |
| CueCalm | 1 | 9042189669 | APMOfficial | Inspirational Moment (c) | 123.6 s | volume 1.5, from 93.95 s, until 119.6 s |
| CueDread | 1 | 1845196851 | APMOfficial | Ominous Dark Tension | 30.6 s | volume 0.9, from 10.5 s, until 28 s |
| CueChase | 1 | 9040161364 | APMOfficial | Impending Peril | 80.1 s | volume 0.8, from 0.1 s, until 32.3 s |
| CueAftermath | 1 | 9045879216 | APMOfficial | Yet the Sun Rose (30c) | 29.8 s | volume 1.8, from 1.2 s, until 27.5 s |
| CueForge | 1 | 91966072704700 | DistrokidOfficial | Viking War Drums | 168.9 s | volume 1.7, pitch 0.889, from 29.96 s |
| CueHero | 1 | 128146142461588 | APMOfficial | Brass and Glory (30s Version) | 30.0 s | volume 0.72, from 0.8 s, until 27.9 s |
| CueWonder | 1 | 1835881576 | APMOfficial | Nebulae | 34.0 s | volume 0.59, from 10.65 s, until 29.2 s |
| CueMagic | 1 | 1842186397 | APMOfficial | Magical Tale (KPM, Mixed Bag 2) | 153 s | volume 1.3, from 0.05 s, until 96 s |
| CueEpic | 1 | 1847791599 | APMOfficial | Heroic Epic Build A | 145.1 s | volume 0.66, pitch 0.944, from 105.9 s |
| CueLegendary | 1 | 9038841123 | APMOfficial | For Honor And Glory E | 47.2 s | volume 0.85, from 20.82 s, until 44 s |
| CueMythic | 1 | 1841703872 | APMOfficial | War of the Gods b 60 | 61.0 s | volume 1, from 31.75 s, until 57.7 s |
| CueSecret | 1 | 9038328601 | APMOfficial | She Was a Great Leader (A) | 121.3 s | volume 0.74, pitch 1.0595, from 31.6 s, until 108 s |
| CueFusion | 1 | 1845429840 | APMOfficial | Epic Visions | 30.8 s | volume 0.82, from 12.1 s, until 29 s |
| CueGift | 1 | 119189558851212 | DistrokidOfficial | The Magic Toy | 127.5 s | volume 0.9, from 91.05 s, until 118 s |
| CueHome | 1 | 111665810991747 | DistrokidOfficial | Golden Meadows in Bloom | 137.8 s | volume 0.94, from 7.85 s |
| RibbonUnwrap | 1 | 9119069259 | ProSoundEffects | Sheet Zuzz 1 | 1.5 s | volume 6, pitch 0.85, from 0.02 s |
| RibbonUnwrap | 2 | 9120081373 | ProSoundEffects | Tissue Paper Movement 4 | 2.8 s | volume 1.9, pitch 0.9, after 0.3 s, from 0.05 s, for 2.4 s |
| RibbonUnwrap | 3 | 9120080336 | ProSoundEffects | Tissue Paper Impact 9 | 0.7 s | volume 0.7, pitch 0.8, from 0.045 s |
| GiftFall | 1 | 9125445731 | ProSoundEffects | Comet Pass By Intense Fiery Whoosh By Sizzli | 4.6 s | volume 0.27, from 0.25 s, for 3.35 s |
| GiftFall | 2 | 9120704341 | ProSoundEffects | Whoosh Deep Booming Blast Reversed At Tail 2 | 3.4 s | volume 1.15, from 0.1 s, for 3.35 s |
| GiftFall | 3 | 9114428748 | ProSoundEffects | Fireball Burning Whoosh By 2 | 5.4 s | volume 0.6, pitch 1.1, from 0.38 s, for 3.35 s |
| CrowdPets | 1 | 9114684964 | ProSoundEffects | Guinea Pig 1 | 3.4 s | volume 2, from 1.14 s |
| CrowdPets | 2 | 9114684964 | ProSoundEffects | Guinea Pig 1 | 3.4 s | volume 2, pitch 0.8, from 0.47 s, for 3 s |
| CrowdPets | 3 | 9117236946 | ProSoundEffects | Parakeet Chirps 6 | 2.7 s | volume 1.35, pitch 0.85, from 0.22 s |
| CrowdPets | 4 | 9114684660 | ProSoundEffects | Guinea Pig 2 | 4.0 s | volume 0.5, pitch 0.9, after 0.9 s, from 1.36 s, for 0.58 s |
| SparkleRise | 1 | 122308667980873 | our own (tools/film_synth.py) | FilmSparkle | 2.8 s | volume 0.62, from 0.02 s |
| SparkleRise | 2 | 9125635650 | ProSoundEffects | Magical Exit Sparkling Pass Bys Clinking Chi | 3.8 s | volume 0.22, after 0.6 s, from 0.15 s |
| ChoirHit | 1 | 9040287613 | APMOfficial | Sudden Strike | 3.2 s | volume 0.6, from 0.27 s |
| ChoirHit | 2 | 9040287976 | APMOfficial | Hold Fast | 2.6 s | volume 0.48, from 0.14 s |
| ChoirHit | 3 | 1848177419 | APMOfficial | Rise Of The Demon King E | 6.6 s | volume 0.35, from 1.04 s |
| ChoirHit | 4 | 1841760097 | APMOfficial | Sole Satum (sting c) | 7.1 s | volume 1.4, from 0.13 s, for 3.8 s |
| ChoirSwell | 1 | 1841760097 | APMOfficial | Sole Satum (sting c) | 7.1 s | volume 1.4, from 0.12 s |
| ChoirSwell | 2 | 1841724780 | APMOfficial | A Silent Prayer (sting b) | 13.5 s | volume 1.2, pitch 0.9, from 2.2 s, for 7.4 s |
| HarpGliss | 1 | 87374708139079 | our own (tools/film_synth.py) | FilmHarp | 3.2 s | volume 0.62 |
| BellToll | 1 | 112960929695096 | our own (tools/film_synth.py) | FilmBell | 7.0 s | volume 0.72 |
| BellToll | 2 | 1836918964 | APMOfficial | Bell Tower | 5.4 s | volume 1.9, pitch 1.03 |
| BellToll | 3 | 1835336539 | APMOfficial | Death Toll Church Bell | 6.1 s | volume 0.24, pitch 1.19, from 0.16 s |
| CrystalRing | 1 | 118248425837230 | our own (tools/film_synth.py) | FilmCrystal | 3.4 s | volume 0.45 |
| CrystalRing | 2 | 9114619221 | ProSoundEffects | Glass Tinks 3 | 2.7 s | volume 3, pitch 1.35, from 0.1 s |
| TimeStop | 1 | 113507793432579 | our own (tools/film_synth.py) | FilmTimeStop | 2.2 s | volume 0.6 |
| TimeStop | 2 | 9120059060 | ProSoundEffects | Time Wave Intense Fluttering Slow Down 1 | 2.7 s | volume 0.75 |
| TimeResume | 1 | 108077175099712 | our own (tools/film_synth.py) | FilmTimeResume | 2.0 s | volume 0.85 |
| TimeResume | 2 | 9126102402 | ProSoundEffects | Time Warp Big Explosion Blast Boom Tonal Tai | 5.7 s | volume 0.3, after 0.3 s, for 4 s |
| TimeResume | 3 | 9120716440 | ProSoundEffects | Whoosh Fast Swish By 4 | 1.9 s | volume 0.6, after 0.15 s, from 0.13 s |
| FireWings | 1 | 9125616715 | ProSoundEffects | Kerosene Explosion Whooshing Poofs Crackling | 1.2 s | volume 1.3, pitch 0.7, from 0.01 s |
| FireWings | 2 | 9114444126 | ProSoundEffects | Fire Whoosh 7 | 0.9 s | volume 0.9, pitch 0.8, from 0.26 s |
| FireWings | 3 | 9114446277 | ProSoundEffects | Fire Whoosh 6 | 1.5 s | volume 0.85, pitch 0.85, after 0.35 s, from 0.19 s |
| FireWings | 4 | 9114428748 | ProSoundEffects | Fireball Burning Whoosh By 2 | 5.4 s | volume 0.65, from 0.4 s, for 3.8 s |

### The loudest moments of the films

Worked out offline by `python tools/film_mix.py moments` (after the limiter, which is on the effects alone; the held breath is in it). A hit should be over the rest of its mix, and no peak over 0 dBFS.

```
monster   peak  -2.3 dBFS at 3.23 s, loudest -14.8 LUFS | limiter 8.8 dB at most, over 3 dB for 3.26 s
          hit at 1.88 s: -15.6 LUFS, +1.5 dB over the 400 ms before it; +9.0 dB over the rest of the mix, +7.2 on a phone
          hit at 2.65 s: -15.0 LUFS, +2.4 dB over the 400 ms before it; +1.6 dB over the rest of the mix, +1.4 on a phone
          hit at 4.48 s: -15.1 LUFS, -0.2 dB over the 400 ms before it; -2.5 dB over the rest of the mix, -3.2 on a phone
crash     peak  -2.4 dBFS at 2.21 s, loudest -15.5 LUFS | limiter 9.1 dB at most, over 3 dB for 2.31 s
          hit at 2.18 s: -16.0 LUFS, +0.4 dB over the 400 ms before it; +6.3 dB over the rest of the mix, +6.6 on a phone
          hit at 5.58 s: -15.7 LUFS, +0.1 dB over the 400 ms before it; +1.2 dB over the rest of the mix, +3.5 on a phone
knock     peak  -2.6 dBFS at 5.53 s, loudest -14.9 LUFS | limiter 10.2 dB at most, over 3 dB for 1.19 s
          hit at 5 s: -14.9 LUFS, +3.1 dB over the 400 ms before it; +12.7 dB over the rest of the mix, +9.4 on a phone
nova      peak  -2.0 dBFS at 2.68 s, loudest -15.4 LUFS | limiter 6.5 dB at most, over 3 dB for 1.65 s
          hit at 1.4 s: -15.8 LUFS, +3.4 dB over the 400 ms before it; +5.5 dB over the rest of the mix, +4.9 on a phone
          hit at 2.6 s: -15.4 LUFS, +2.7 dB over the 400 ms before it; +3.1 dB over the rest of the mix, -0.1 on a phone
glass     peak  -3.3 dBFS at 4.96 s, loudest -16.1 LUFS | limiter 9.6 dB at most, over 3 dB for 2.91 s
          hit at 3.5 s: -18.3 LUFS, +4.8 dB over the 400 ms before it; +4.8 dB over the rest of the mix, +6.8 on a phone
forge     peak  -1.3 dBFS at 3.02 s, loudest -15.0 LUFS | limiter 9.3 dB at most, over 3 dB for 1.99 s
          hit at 3 s: -15.0 LUFS, +3.3 dB over the 400 ms before it; +6.2 dB over the rest of the mix, +9.6 on a phone
          hit at 4.8 s: -15.6 LUFS, +1.8 dB over the 400 ms before it; +6.6 dB over the rest of the mix, +8.9 on a phone
fusion    peak  -2.3 dBFS at 6.32 s, loudest -14.1 LUFS | limiter 8.5 dB at most, over 3 dB for 0.93 s
          hit at 6 s: -14.1 LUFS, +6.2 dB over the 400 ms before it; +9.5 dB over the rest of the mix, +8.7 on a phone
gift      peak  -1.6 dBFS at 6.21 s, loudest -15.1 LUFS | limiter 9.1 dB at most, over 3 dB for 1.22 s
          hit at 4.6 s: -16.4 LUFS, +1.4 dB over the 400 ms before it; +17.5 dB over the rest of the mix, +16.0 on a phone
          hit at 6.2 s: -15.1 LUFS, +2.3 dB over the 400 ms before it; +7.7 dB over the rest of the mix, +7.8 on a phone
sun       peak  -1.7 dBFS at 6.12 s, loudest -15.2 LUFS | limiter 8.1 dB at most, over 3 dB for 1.31 s
          hit at 6.12 s: -15.2 LUFS, +1.3 dB over the 400 ms before it; +7.4 dB over the rest of the mix, +6.0 on a phone
takeoff   peak  -3.4 dBFS at 2.90 s, loudest -16.5 LUFS | limiter 8.4 dB at most, over 3 dB for 1.27 s
          hit at 2.1 s: -16.9 LUFS, +21.2 dB over the 400 ms before it; +18.1 dB over the rest of the mix, +13.7 on a phone
home      peak  -2.2 dBFS at 3.51 s, loudest -15.2 LUFS | limiter 7.7 dB at most, over 3 dB for 0.61 s
          hit at 3.5 s: -15.3 LUFS, +6.9 dB over the 400 ms before it; +11.8 dB over the rest of the mix, +7.6 on a phone
solar     peak  -3.8 dBFS at 2.61 s, loudest -15.8 LUFS | limiter 7.5 dB at most, over 3 dB for 0.84 s
          hit at 2.3 s: -16.0 LUFS, +1.8 dB over the 400 ms before it; +25.4 dB over the rest of the mix, +32.7 on a phone
storm     peak  -2.1 dBFS at 3.42 s, loudest -16.0 LUFS | limiter 6.3 dB at most, over 3 dB for 0.57 s
          hit at 3.4 s: -16.0 LUFS, +22.5 dB over the 400 ms before it; +11.8 dB over the rest of the mix, +13.3 on a phone
eclipse   peak  -1.0 dBFS at 3.73 s, loudest -16.0 LUFS | limiter 7.2 dB at most, over 3 dB for 0.57 s
          hit at 3.7 s: -16.0 LUFS, +13.7 dB over the 400 ms before it; +23.4 dB over the rest of the mix, +18.6 on a phone
```

And every pet reveal from start to end (`python tools/film_mix.py worlds`, which reads the cues out of `src/client/Pets/RevealWorlds`), 2026-12-22. "Middle" is the loudness the film has for half of its length. The hits listed one by one are those that do not stand out by 2 dB: thunder in a barrage, a second blow on the tail of the first.

```
Celestial  22.9 s, 20 sounds, peak  -3.1 dBFS at 0.36 s, loudest -15.2 LUFS, middle -19.9 | limiter 7.1 dB at most, over 6 dB for 0.02 s | 3 hits, 2 at least 2 dB over the rest
           12.03 s -0.1 dB, -0.7 on a phone: ChoirHit 0.8
Common      9.4 s, 12 sounds, peak  -4.2 dBFS at 3.96 s, loudest -16.2 LUFS, middle -21.7 | limiter 2.6 dB at most, over 6 dB for 0.00 s | 1 hits, 1 at least 2 dB over the rest
Cosmic     25.0 s, 23 sounds, peak  -3.1 dBFS at 16.16 s, loudest -14.8 LUFS, middle -18.4 | limiter 6.1 dB at most, over 6 dB for 0.00 s | 6 hits, 5 at least 2 dB over the rest
           16.10 s +1.2 dB, +2.3 on a phone: HitMagic 1
Divine     21.1 s, 27 sounds, peak  -3.1 dBFS at 6.58 s, loudest -15.3 LUFS, middle -18.3 | limiter 8.8 dB at most, over 6 dB for 0.55 s | 6 hits, 4 at least 2 dB over the rest
            6.00 s -1.0 dB, +0.8 on a phone: HitMetal 1
           14.68 s -4.9 dB, -3.1 on a phone: HitCrater 0.6
Epic       15.7 s, 29 sounds, peak  -1.5 dBFS at 9.23 s, loudest -14.1 LUFS, middle -16.5 | limiter 8.7 dB at most, over 6 dB for 0.55 s | 12 hits, 4 at least 2 dB over the rest
            0.62 s +1.4 dB, -3.7 on a phone: HitSub 1
            2.45 s +0.7 dB, +2.6 on a phone: HitThunder2 1
            4.47 s -1.3 dB, -1.0 on a phone: HitThunder1 0.75
            4.92 s -4.0 dB, -3.6 on a phone: HitThunder1 0.75
            5.17 s -4.1 dB, -3.5 on a phone: MonsterBreath 0.6, HitThunder1 0.75
            5.60 s -3.9 dB, -3.1 on a phone: HitThunder1 0.75
            7.15 s +1.4 dB, +1.7 on a phone: HitGlass 1
            7.65 s +0.3 dB, -0.4 on a phone: HitGlass 1
Eternal    24.1 s, 36 sounds, peak  -2.0 dBFS at 14.68 s, loudest -15.4 LUFS, middle -19.4 | limiter 6.9 dB at most, over 6 dB for 0.05 s | 5 hits, 4 at least 2 dB over the rest
            3.55 s -2.9 dB, -3.5 on a phone: HitCrater 0.5
           left out: dial at HitMetal
Legendary  19.3 s, 51 sounds, peak  -1.5 dBFS at 10.32 s, loudest -14.2 LUFS, middle -17.2 | limiter 5.1 dB at most, over 6 dB for 0.00 s | 3 hits, 3 at least 2 dB over the rest
           left out: stair 0.62 + 0.4 * (i - 1) + 0.26 HitCrater
Mythic     22.2 s, 31 sounds, peak  -1.8 dBFS at 16.63 s, loudest -14.6 LUFS, middle -17.7 | limiter 8.9 dB at most, over 6 dB for 0.48 s | 5 hits, 4 at least 2 dB over the rest
            4.82 s -2.5 dB, -1.4 on a phone: HitCrater 0.8
Rare       13.2 s, 19 sounds, peak  -2.7 dBFS at 6.32 s, loudest -15.6 LUFS, middle -18.4 | limiter 6.6 dB at most, over 6 dB for 0.05 s | 5 hits, 3 at least 2 dB over the rest
            6.00 s -0.5 dB, +0.9 on a phone: HitGlass 0.7, CueWonder 1
            8.28 s -2.4 dB, -3.0 on a phone: HitCrater 0.55, SparkleRise 1
Sacred     19.6 s, 27 sounds, peak  -2.5 dBFS at 3.51 s, loudest -14.8 LUFS, middle -17.8 | limiter 6.3 dB at most, over 6 dB for 0.02 s | 4 hits, 2 at least 2 dB over the rest
            9.78 s -5.1 dB, -5.0 on a phone: HitMagic 0.5
           12.30 s +1.4 dB, +0.6 on a phone: HitMagic 1
Secret     29.0 s, 32 sounds, peak  -2.7 dBFS at 20.05 s, loudest -15.4 LUFS, middle -19.7 | limiter 9.6 dB at most, over 6 dB for 0.52 s | 11 hits, 9 at least 2 dB over the rest
           10.88 s +1.6 dB, +2.9 on a phone: HitCrater 1
           11.88 s +1.4 dB, +2.2 on a phone: HitCrater 1
Supreme    27.1 s, 42 sounds, peak  -2.3 dBFS at 15.13 s, loudest -15.2 LUFS, middle -19.3 | limiter 9.6 dB at most, over 6 dB for 0.22 s | 6 hits, 6 at least 2 dB over the rest
Uncommon   11.1 s, 16 sounds, peak  -3.4 dBFS at 5.74 s, loudest -15.1 LUFS, middle -18.4 | limiter 3.1 dB at most, over 6 dB for 0.00 s | 1 hits, 1 at least 2 dB over the rest
```

### One level for the music, and every sound rings out (2026-12-22)

The owner heard the music dim and sounds being cut off, and after a first round still "some cuts / bugs in the music and vfx layering / audio". The offline checks had missed those, so `tools/sound_trace.py` now writes down what every sound of the running game does, frame by frame, through a whole session (joining, the hub, two flights and falls, every film, films at double speed), puts the mix together again from it and lists what a player would hear as a fault. It agrees with Studio's own recording of the output to within 1 dB. It found 282 faults in 12 minutes of play, and 3 now. How it works since then:

- Nothing turns the music down: no step back under a hit, in a film or a popup, no silence between two tracks. The held breath and the limiter leave it alone, and one piece always crosses into the next.
- A leveller on the music (`AudioConfig.Level`) lifts what a recording itself plays softly, so that a quiet passage of a cue is not heard as the music dimming. The Settings slider comes after it. Roblox's compressor takes 4 dB more than the textbook sum for its settings, so the makeup is 13.5 dB: measured in Studio's recording of the output, with 9.5 dB all music came out softer than before.
- The four playlist tracks are all -25.5 LUFS in the middle as heard (the old ones were -25.6, -31.4, -27.2 and -28.7), the cues -23 to -26 (they were -19.4 to -26.5), both before the leveller. From skips a quiet start and Till a quiet end. CueEpic has a pause of 12 dB before its big moment, which films that let its build-up play would pass through: there it is played up to three times as loud (its Lift).
- Every sound rings out or fades for at least half a second, also a 3D one whose part goes away. A key has up to 12 voices; with 3, every fourth ring of the fast wings cut the first one off.
- The held breath lets what still rings die away like an echo, in 0.6 s. It took 0.3 s, and most of the fall came in the last tenth: a thunder that was still rolling was gone at once.
- What goes on sounding (rain, wind, a film's bed) stays out of the limiter. Every hit pulled it down by up to 12 dB.
- Roblox streams a recording of over 10 s: it sounds 40 to 110 ms after it was started, however long it has been loaded, so thunder rolls, choirs and film music came apart from the short parts of the same hit. Their voices now stand ready at their first second, at speed 0, and come at once. One that is entered part way needs 0.12 s for that, now and then 0.25 s: music that fades in is given 0.3 s.
- While a cue still has to load (a phone loads most of them when they are first wanted) the playlist plays on, whatever happens in the game meanwhile: a flight that ended in that moment had no music for two seconds. Of several cues still loading, only the last one asked for stays: before, one that came late or never left two pieces on top of each other.
- A new voice also needs a moment to load, so one is always kept spare, and after joining 16 sounds load at a time. One by one, the last was there after more than a minute.
- Two copies of one recording a few milliseconds apart sound hollow: one voice plays both, as loud as the two. A key asked for twice in one moment keeps its pitch for that, too.
- For is a length of the recording: a call with a higher Pitch ends its part sooner, at the same place. Before, a pet's yelp called at 1.4 ran on into the next word of its recording and was cut there.
- A loop goes round between From and Till, past the place where its recording fades in and out.

`python tools/film_mix.py cuts` finds a sound that is let play only in part and would sound cut, `python tools/film_mix.py holes` a hole in the music or at a loop's turn: none now.

### New music for the hub and the flight (2026-12-22)

The owner asked "Can we get better music?". The old four (Bright Heart House, Sunny Vows Dance, Energy for Speed, Energetic FPS) were dance and shooter tracks that had nothing to do with wings, flying or mythology, and one of them broke off every half minute. The hub now has light, happy strings, the flight an orchestra. Chosen from 2,470 store tracks by title, description and tags, then measured second by second: a track may not fall more than 6 dB for more than 3 s. Nobody has listened to them yet.

Next best, measured and steady too: A Hero's Tale 1837275510 (86 bpm, the steadiest of all), Symphonic Adventure Game 1836058127 (From 15, Till 104.5, Volume 0.84), Business As Usual 9043322884 (C major, 108 bpm), The Magic Carousel 1838596564 (glockenspiel and strings, A minor).

Measured and left out because they build up or fall away by 8 dB and more: Starlight Dance, Elven Forest 1 and 2, Good Witch, A New Hope, Parade of Champions, Race to the Moon, To the Rescue, Waltz of the Planets, Magical Flight, Enchanted Kingdom, Morning Skies 9046390239, Light Adventure Game Music 85671773621306, Soft Adventure Game Music 105271286761265, Taking Shape 9043323553.

### Everything checked: levels, doubles, Boreas' music (2026-12-26)

The owner: "check through all audio, background tracks, sfx, and noises that are being played, make sure theres no unintentional overlap, music is consitent in the background, it switches to festive music during the event, and sfx arent way too loud aswell". Every key with its file, its loudness as heard and who plays it is in `LEVELS.md` (`python tools/film_mix.py levels` writes it and stops at a key that is over its step). All of this is worked out offline; nobody has listened to it yet.

- Louder than everything else and heard all day: the gate between two sections (-11.4 LUFS; the biggest film hits were at -13). It is at -20.5 now. All effects of the films are 2.5 dB softer (`FilmGain`), so they keep their places to each other, the roar and the sonic boom 4.4 dB; the big tunes of the older keys (Fanfare, EventStart, RevealLegendary, RevealSecret, BannerSlam, CloudShatter) 1.5 to 3.1 dB. The limiter holds at -11 instead of -9: the loudest film moments come out at -15.4 to -18.6 LUFS (they were -14.1 to -16.5), the music's own peaks are -18 to -20.
- What comes many times a second has a number of voices of its own (`Most`: coins, rings, stars, wing beats, clicks, ticks, pops, pets), at which nothing that is still heard is lost.
- The same key asked for twice within 0.04 s is one sound. Taken out because two sounds did one job in the same moment: the second whoosh at the short way home, the first way home, a warp to a station, every ring in a film moment, one take-off, three Workshop films, the thunder dash, the far arrival, the cloud launch and the fall's chase; a second landing chime in three reveals and one way home; the second purchase sound of the Sky Tree.
- WindHiss and GlideWind blew on after the films that started them. They end with the film now.
- Roblox's own sounds of the body (steps, jump, fall) belonged to no group: the effects slider did not reach them. They are in SFX now, and silent while the body is held in flight.
- Boreas: while he is there his playlist plays in the hub and in flight, 4 s of crossing in and out; launching and landing do not change the song. MusicWinter joins the hub's playlist for Frostfall's two weeks. The other sky events have no music of their own.

| Key | Asset id | Creator | Name | Length | Why |
|---|---|---|---|---|---|
| MusicFrost1 | 9038460626 | APMOfficial | Christmas Journey (Underscore) | 82 s | strings and glockenspiel; measured: Volume 1.5, Till 73.5 |
| MusicFrost2 | 9038459639 | APMOfficial | Christmas Adventure (Underscore) | 103 s | strings, piano, glockenspiel; wondrous, magical |
| MusicFrost3 | 9038460178 | APMOfficial | Christmas Frenzy (Underscore) | 118 s | strings, glockenspiel; fast, driving |
| MusicFrost4 | 9038460863 | APMOfficial | Christmas Knight (Underscore) | 101 s | piano, glockenspiel; fast, delicate, magical |
| MusicWinter | 9038462201 | APMOfficial | Christmas Tradition (Underscore) | 82 s | glockenspiel, piano, woodwinds, horns |

All five are from one album (Kosinus, Christmas Adventure) in Roblox's licensed library, chosen by title, description and length. Only MusicFrost1 is measured: the samples of the others have to be fetched in Studio (`sound_measure.py fetch`), then `python tools/film_mix.py tune` sets their Volume, From and Till; until then they have the first one's Volume. Next best: Christmas Tale (Underscore) 9038461826, 79 s; Christmas Myth 9038461308, 79 s.

### In the game

`python tools/audio_check.py` in Play, 2026-12-23: all 56 checks pass; 130 keys (231 sounds) play. It then plays the loudest moments and records what the players hear (Studio's own recording):

| Moment | Peak dBFS | Loudest LUFS | Its hits: second, how far over the rest of the mix |
|---|---|---|---|
| monster | -1.0 | -15.3 | 1.88 s +9.0 dB, 2.65 s +1.6 dB, 4.48 s -2.5 dB |
| crash | -1.4 | -15.7 | 2.18 s +6.3 dB, 5.58 s +1.2 dB |
| knock | -0.6 | -15.2 | 5 s +12.7 dB |
| nova | -1.7 | -15.5 | 1.4 s +5.5 dB, 2.6 s +3.1 dB |
| glass | -0.3 | -16.0 | 3.5 s +4.8 dB |
| forge | -0.1 | -16.1 | 3 s +6.2 dB, 4.8 s +6.6 dB |
| fusion | -0.8 | -14.7 | 6 s +9.5 dB |
| gift | -0.2 | -15.2 | 4.6 s +17.5 dB, 6.2 s +7.7 dB |
| sun | -0.1 | -15.3 | 6.12 s +7.4 dB |
| takeoff | -1.3 | -16.5 | 2.1 s +18.1 dB |
| home | -2.0 | -15.4 | 3.5 s +11.8 dB |
| solar | -1.0 | -15.5 | 2.3 s +25.4 dB |
| storm | -1.7 | -16.0 | 3.4 s +11.8 dB |
| eclipse | -0.6 | -14.9 | 3.7 s +23.4 dB |

Every hit is within 1.5 dB of what the offline mix says, so the offline numbers can be trusted. The one under the rest is the third blow of the fall film's hand, which the film asks for more softly than his roar.

The films below were recorded before the leveller.

Films that were recorded while they played, with everything else of the game in them. The ones recorded before 00:47 on 2026-12-22 still had the limiter 1 dB higher and the older pet voices:

| Film | Recorded | Length | Peak dBFS | Loudest LUFS | On a phone | Silent |
|---|---|---|---|---|---|---|
| The first join | 22 01:30 | 27.52 s | -2.4 | -15.7 | -18.3 | nowhere |
| The first flight home | 22 01:31 | 21.25 s | -3.0 | -15.8 | -19.9 | nowhere |
| Take-off and a new section | 22 01:33 | 22.46 s | -3.5 | -13.9 | -14.1 | nowhere |
| Take-off, short | 22 01:34 | 7.32 s | -3.3 | -16.7 | -19.2 | nowhere |
| The flight home | 22 01:34 | 17.17 s | -3.0 | -15.8 | -17.7 | nowhere |
| The second flight home | 22 01:35 | 9.15 s | -3.2 | -15.8 | -18.4 | nowhere |
| In flight: rings, a dash, a storm cloud | 22 00:01 | 23.51 s | -2.0 | -13.6 | -13.8 | nowhere |
| The fall and the rescue | 22 03:12 | 29.06 s | -2.7 | -15.9 | -18.4 | nowhere |
| The fall, short | 22 03:12 | 10.75 s | -3.5 | -16.0 | -19.2 | nowhere |
| Workshop: speed | 22 01:21 | 9.17 s | -4.5 | -17.6 | -20.2 | nowhere |
| Workshop: glide | 22 01:21 | 8.68 s | -4.4 | -17.0 | -20.2 | nowhere |
| Workshop: size | 22 01:21 | 8.75 s | -3.4 | -16.5 | -20.3 | nowhere |
| Workshop: a new look | 22 01:22 | 8.79 s | -3.8 | -15.8 | -19.3 | nowhere |
| Workshop, skipped after 2 s | 22 01:15 | 6.61 s | -5.6 | -18.2 | -21.0 | nowhere |
| New wings | 22 02:38 | 26.71 s | -2.1 | -15.5 | -18.0 | nowhere |
| Three pets into one | 22 02:37 | 15.45 s | -2.5 | -14.9 | -17.6 | nowhere |
| A gift pet | 22 02:38 | 19.05 s | -2.8 | -15.2 | -17.8 | nowhere |
| A finished index page | 22 02:39 | 19.54 s | -3.5 | -15.5 | -17.0 | 9.95 to 10.4 s |
| New wings, short | 22 02:39 | 12.07 s | -2.9 | -15.3 | -18.7 | nowhere |
| A gift pet, short | 22 02:40 | 9.64 s | -2.2 | -15.3 | -18.6 | nowhere |
| Three pets into one, short | 22 02:39 | 9.15 s | -3.2 | -15.0 | -17.6 | nowhere |
| Pet reveal, Common | 22 00:59 | 18.17 s | -3.8 | -17.9 | -19.0 | nowhere |
| Pet reveal, Uncommon | 22 01:00 | 21.15 s | -3.3 | -16.2 | -17.3 | nowhere |
| Pet reveal, Rare | 22 01:01 | 24.55 s | -2.3 | -16.3 | -17.4 | nowhere |
| Pet reveal, Epic | 22 01:03 | 28.73 s | -2.4 | -15.3 | -18.6 | nowhere |
| Pet reveal, Legendary | 22 01:04 | 33.46 s | -2.2 | -15.3 | -16.9 | nowhere |
| Pet reveal, Mythic | 22 01:06 | 37.83 s | -2.3 | -15.2 | -18.2 | nowhere |
| Pet reveal, Celestial, its world only | 22 03:04 | 22.76 s | -3.9 | -16.0 | -16.6 | nowhere |
| Pet reveal, Cosmic, its world only | 22 03:05 | 24.75 s | -2.8 | -15.7 | -16.8 | 13.15 to 13.7 s |
| Pet reveal, Divine, its world only | 22 03:04 | 22.08 s | -2.1 | -15.6 | -17.8 | nowhere |
| Pet reveal, Eternal, its world only | 22 03:05 | 23.74 s | -3.2 | -15.6 | -19.4 | 12.25 to 12.8 s |
| Pet reveal, Sacred, its world only | 22 03:03 | 20.74 s | -2.9 | -15.8 | -17.8 | 7.15 to 8 s |
| Pet reveal, Secret, its world only | 22 03:07 | 28.74 s | -3.1 | -15.9 | -18.1 | 5.45 to 6.25 s, 6.65 to 7.3 s, 7.75 to 8.15 s |
| Pet reveal, Supreme, its world only | 22 03:06 | 26.75 s | -2.7 | -16.3 | -17.3 | 15.2 to 16.05 s |
| A sky event comes, the solar flare | 22 02:53 | 11.63 s | -3.8 | -15.4 | -16.9 | nowhere |
| A sky event comes, the storm | 22 02:53 | 11.63 s | -3.6 | -15.2 | -18.8 | 3.65 to 4.05 s, 3.75 to 4.2 s |
| A sky event comes, the eclipse | 22 02:53 | 11.65 s | -3.7 | -15.4 | -18.1 | nowhere |
| The daily chest | 22 02:54 | 9.30 s | -6.9 | -19.3 | -21.6 | nowhere |
| A gift is claimed | 22 02:54 | 10.43 s | -6.9 | -19.3 | -21.8 | 0.9 to 1.6 s |

Sound memory: 149 MB in Play with everything loaded, about 100 MB of it the films' (150 sounds, 44 minutes; measured in Studio on the PC). So that a phone holds up, it loads the short sounds and the music that every player meets (about 43 MB) at the start, one after another, and the beds, loops and other music when they are first played; one that arrives late joins in at the second where it should be by then. A computer loads everything ahead. A real phone has not been measured.

### Our own sounds

Made with `python tools/film_synth.py`, which also checks them, because the store has nothing that fits: a harp glissando, a bell and a glass note on an exact pitch, bells that climb, time stopping and starting again, a turning wind that loops without a seam, a heartbeat that a phone's speaker can play. Uploaded with `tools/oc_upload.py` (14 of this month's 100 audio uploads used, these eight included), then read back from Roblox and compared with their files: length, loudness and peak agree.

| File in assets/audio/gen | Asset id | Length | Used in |
|---|---|---|---|
| FilmHarp.wav | 87374708139079 | 3.2 s | HarpGliss |
| FilmBell.wav | 112960929695096 | 7.0 s | BellToll |
| FilmCrystal.wav | 118248425837230 | 3.4 s | CrystalRing |
| FilmSparkle.wav | 122308667980873 | 2.8 s | SparkleRise |
| FilmTimeStop.wav | 113507793432579 | 2.2 s | TimeStop |
| FilmTimeResume.wav | 108077175099712 | 2.0 s | TimeResume |
| FilmTornado.wav | 118622078248534 | 8.0 s, loops | TornadoLoop |
| FilmHeart.wav | 138232461248150 | 0.6 s | Heartbeat |

The other `Film*.wav` files are spares that were not uploaded, because the store's recordings were richer. FilmYelp, FilmJoy and FilmSpirit are the ones to try if PetYelp, PetJoy or SpiritCall sound wrong.

### Music to try instead

- CueCalm: 9048112554 Into The Atmosphere (b), its bass enters at 12.6 s
- CueAftermath: 9045880234 Eggshell (30ca), much quieter
- CueWonder: 9043542688 Fantastic Adventures (a 30), payoff at 12.54 s
- CueLegendary: 104133419526684 Epic Trailer Crown of the Infinite, payoff at 75.69 s after 1.7 s of silence
- CueSecret: 1836742319 Desolate Monastery, payoff at about 11.5 s
- CueHome: 1835281089 Happy Prospects 30C, full from its first second

### Rejected for the films

- Changed the same evening for real animals: Seahorse Whine 9118874098, 9118874210, 9118870964, 9118860934 (a person who imitates a horse; they were PetYelp and PetJoy) and Baboons Excited Barks 9113228751 (its cage rumbles under 250 Hz; it was CrowdPets).
- Singing in it: 75722791666162 The Quiet After the Storm, 114683741744725 You Found Me, My Puppy.
- Not what the name says: Mountain Wind 105910619640068, Wind over Mountains 134544202942897, Crackling Fire Story Time 137223759236053 and Burning Wood Crackle 106943808260134 are music; Toxic Fire has growling voices; Rain Of Fire has squeaking bursts; Lava Weirdness is described as "farty" rumbles; Happy Ending 1835596484 is a slide-whistle joke.
- Nearly nothing left on a phone: 107920620211379 Nordic Battle Hymns (86 % under 80 Hz), 9044404717 Sinister Psyche, 1840777445 Worlds Of Darkness.
- Wrong shape: 1835295015 Forging The Army 30A (seven beats to the bar, cannot meet the hammer's blows), 140040127657399 Gods Of Olympus (loses its lows at the payoff), 115822982102643 Calm Skies (one plucked guitar in E minor).

### Older keys put right for the films

The films also play keys from the first table, and those had never been measured. Many could not be heard under the music (the hub's plays at about -23 to -28 LUFS), some start with up to 0.3 s of silence, so they came after the picture, and LandingBoom, LaunchThump and Heartbeat were nothing but sub, which a phone's speaker cannot play. All of these play in the game outside the films too. As heard at each key's own volume, before -> now:

| Key | Changed | Loudest 400 ms (LUFS) | On a phone | Within 6 dB of its top after |
|---|---|---|---|---|
| Purchase | starts 0.11 s in | -29 -> -29 | -29 -> -29 | 103 -> 1 ms |
| CoinGain | 2.5 times louder | -43 -> -35 | -43 -> -35 | 0 -> 0 ms |
| BannerDrop | starts 0.28 s in | -33 -> -33 | -33 -> -33 | 304 -> 1 ms |
| TimingPerfect | starts 0.28 s in | -28 -> -28 | -28 -> -28 | 273 -> 1 ms |
| TimingMiss | starts 0.23 s in | -35 -> -35 | -35 -> -35 | 330 -> 24 ms |
| LaunchThump | a body under it: 1837829309 at volume 0.5 | -28 -> -21 | -54 -> -30 | 6 -> 6 ms |
| WindLoop | volume 0.4 -> 1 | -44 -> -36 | -51 -> -43 | 0 -> 0 ms |
| RingChime | 5 times louder | -46 -> -32 | -46 -> -32 | 0 -> 0 ms |
| RingBody | 2 times louder, starts 0.05 s in | -43 -> -37 | -64 -> -58 | 44 -> 7 ms |
| PickupChime | starts 0.11 s in | -32 -> -32 | -32 -> -32 | 104 -> 0 ms |
| PickupBody | 4 times louder | -54 -> -41 | -57 -> -45 | 0 -> 0 ms |
| CloudShatter | starts 0.05 s in | -20 -> -20 | -20 -> -20 | 116 -> 65 ms |
| LandingBoom | starts 0.05 s in, a body under it: 9125965053 at volume 1.2 | -36 -> -24 | -65 -> -27 | 102 -> 17 ms |
| LandingChime | starts 0.75 s in | -33 -> -33 | -33 -> -33 | 861 -> 505 ms |
| WingFlap | 2.2 times louder, starts 0.03 s in | -45 -> -39 | -46 -> -39 | 41 -> 11 ms |
| WingFlapBig | 2.2 times louder, starts 0.09 s in | -42 -> -35 | -43 -> -36 | 110 -> 20 ms |
| WingJet | 2.2 times louder | -41 -> -34 | -41 -> -34 | 277 -> 277 ms |
| WingCrystal | 2.2 times louder, starts 0.11 s in | -46 -> -39 | -46 -> -39 | 104 -> 0 ms |
| FallWind | 3 times louder | -36 -> -26 | -38 -> -28 | 0 -> 0 ms |
| Heartbeat | asset 9113042060 -> 138232461248150 | -40 -> -25 | -66 -> -35 | 81 -> 0 ms |
| BreathIn | 8 times louder | -51 -> -33 | -51 -> -33 | 1 -> 1 ms |
| BodyThud | 8 times louder | -47 -> -29 | -55 -> -37 | 0 -> 0 ms |
| PetGreet | 2.5 times louder | -39 -> -31 | -39 -> -31 | 55 -> 55 ms |
| WakeChime | 1.6 times louder, starts 0.75 s in | -36 -> -32 | -36 -> -32 | 861 -> 505 ms |
| RevealPop | starts 0.16 s in | -38 -> -38 | -38 -> -38 | 168 -> 8 ms |
| EggCrack | starts 0.16 s in | -27 -> -27 | -27 -> -27 | 188 -> 28 ms |
| Fanfare | pitch 0.94 -> 0.994 | -17 -> -16 | -19 -> -19 | 68 -> 64 ms |
| ForgeWhoomph | 2 times louder, starts 0.17 s in | -36 -> -30 | -39 -> -33 | 324 -> 98 ms |
| WingGrow | 3.5 times louder | -43 -> -33 | -43 -> -33 | 848 -> 848 ms |
| GlideShimmer | 3 times louder | -44 -> -34 | -44 -> -34 | 42 -> 42 ms |

The second round (2026-12-22, evening: "There are still some cuts / bugs in the music and vfx layering / audio"), found with `python tools/sound_trace.py`: these were either not heard under what sounds with them, or began with silence and so came after their picture.

| Key | Changed | Loudest 400 ms (LUFS) | On a phone | Within 6 dB of its top after |
|---|---|---|---|---|
| CoinGain | 1.6 times louder | -35 -> -30 | -35 -> -30 | 0 -> 0 ms |
| BannerSlam | starts 0.04 s in | -19 -> -19 | -21 -> -21 | 53 -> 16 ms |
| TimingTick | 1.5 times louder | -41 -> -38 | -41 -> -38 | 3 -> 3 ms |
| LaunchWhoosh | starts 0.07 s in | -27 -> -27 | -27 -> -27 | 477 -> 313 ms |
| StaminaSputter | starts 0.17 s in | -26 -> -26 | -32 -> -32 | 1278 -> 1113 ms |
| GateShatter | starts 0.03 s in | -11 -> -11 | -11 -> -11 | 38 -> 10 ms |
| DiveWhoosh | starts 0.17 s in | -24 -> -24 | -26 -> -26 | 586 -> 416 ms |
| PetGreet | 1.4 times louder, starts 0.04 s in | -31 -> -28 | -31 -> -28 | 56 -> 21 ms |
| RevealPop | 3.2 times louder | -38 -> -28 | -38 -> -28 | 10 -> 10 ms |
| RevealLegendary | starts 0.08 s in | -16 -> -16 | -17 -> -17 | 563 -> 483 ms |
| RevealMythic | starts 0.27 s in | -20 -> -20 | -20 -> -20 | 1178 -> 907 ms |
| PowerUp | starts 0.48 s in | -21 -> -21 | -22 -> -22 | 923 -> 443 ms |
| EventStart | starts 0.04 s in | -16 -> -16 | -18 -> -18 | 64 -> 19 ms |
| Fanfare | starts 0.04 s in | -16 -> -16 | -19 -> -19 | 64 -> 19 ms |
| Charge | starts 0.48 s in | -25 -> -25 | -26 -> -26 | 768 -> 368 ms |
| Whirl | starts 0.17 s in | -27 -> -27 | -29 -> -29 | 450 -> 319 ms |
| StormGust | starts 0.04 s in | -22 -> -22 | -25 -> -25 | 166 -> 126 ms |
| WingGrow | starts 0.09 s in | -33 -> -33 | -33 -> -33 | 1188 -> 1099 ms |
| SpeedRush | starts 0.24 s in | -27 -> -27 | -34 -> -34 | 438 -> 229 ms |
| FxFeatherTrail | starts 0.07 s in | -47 -> -47 | -47 -> -47 | 710 -> 651 ms |
| FxHaloWake | starts 0.39 s in | -44 -> -44 | -44 -> -44 | 929 -> 642 ms |
| FxMythicPlumage | starts 0.30 s in | -44 -> -44 | -44 -> -44 | 998 -> 767 ms |

## A film of its own for each pair of wings (2026-12-23)

The owner: "the forge cutscenes are basically all the same". Ten films (docs/SET_FILMS.md section 6), each with its own bed, its own music and its own small sounds; no two share a piece of music or a bed, and no other key uses one of them. Nobody here can hear: every choice was measured (tools/sound_measure.py, tools/film_mix.py) and mixed with the film's other sounds.

**Rainbow.** Rain (RainLoop), then "Dawn Chorus (a)" (APM, Expansive Orchtronica): scurrying piano, plucks and light strings that run. Its bass comes in 7.3 s before the full tune, just as the ride starts, and the tune opens at 22.02 s, at the top of the ski jump. The seven harp notes are tuned to it (A).

**Thunder.** "Battle Divine" (APM, Heroes United): fast drums, choir and brass. Two seconds before its blow at 91.14 s the music holds its breath by itself, exactly where he stands still; a lift keeps that breath from becoming a hole.

**Jets.** "Rocket Launch" (APM, Epic Space): written as a countdown, "tension and anticipation builds to lift off at 36 seconds with a crescendo of roaring brass". The lift-off (36.09 s) is aimed at the ring of cloud.

**Moon.** "Weightless Serenity - No Piano" (APM, Women Composers Series): one quiet singing-bowl tone, then a single warm swell that tops out from 12.6 s on. It starts only when the crystal has been touched.

**Stars.** "The Secret Miracle" (APM, Fantasia): solo flute, harp and strings, which join 6.8 s before the full theme at 42.71 s. The star notes are tuned to it (F).

**Phoenix.** "A Place for Hope Part 1" (APM, Requiem): soft and tender, from 46 s on it climbs, with the mixed choir and the orchestra at 49.63 s and again 4.96 s later.

**Arcade.** "Playfully Determined" (APM, 8 Bit Days): a thin chip tune with a beat for nine seconds, then a gap of a quarter of a second and the wide chords with the bass at 50.70 s. The coin is tuned to it (C).

**Ravens.** "As the Crow Flies" (APM, Fragments of Film): "a dark and suspenseful start ... a sense of tension that breaks into a big cinematic orchestral sweeping crescendo". Low beats, from 28 s only a thin ringing note, the blow at 31.99 s. The black silence itself has to come from the film (Hush): a piece with a real silence in it would be a hole in the music.

**Olympus.** "Olympic Victory" (APM, Rise Of Heroes): "triumphant fanfare opening with brass and choir". Its big chords come every 3.7 s; the fourth, at 12.08 s, is the one that lands. The trumpet call is tuned to it (D).

**Glass.** "Frozen in Time (a)" (APM, Abstract Stories): string figures over still synths, in waves of 6.5 s. The wave at 72.05 s is the big moment, the next one comes 6.53 s later, when time goes on.

| Key | For what, and why these | As heard: longest, loudest 400 ms, the same on a phone, peak (dBFS) | Attack, big moment | Under 80 Hz / to 250 / to 2000 / above, % |
|---|---|---|---|---|
| CueRainbow | music of the Rainbow film: playful, light, runs from the first second | 127.4 s, -20.0 LUFS, -22.4 on a phone, -6.9 | big moment 22.02 s into the recording, up to 12 s of build-up | 18 / 37 / 43 / 1 |
| HarpNote | one note a bead of colour, up the scale; our own, because a recorded harp note is never alone | 2.8 s, -17.5 LUFS, -17.7 on a phone, -6.3 | 0 ms, loudest at 0.00 s | 0 / 0 / 97 / 3 |
| SurfRide | he surfs the rainbow, up to 7.3 s: water spray, the wash at a sailing boat's bow and a sliding board under it; together they stay level where each of them swells and falls | 7.3 s, -19.0 LUFS, -19.1 on a phone, -6.1 | 27 ms, loudest at 4.65 s | 0 / 4 / 50 / 45 |
| WaterSplash | a toe or a wing strikes the water: a big splash and the hiss of its fan | 2.4 s, -17.2 LUFS, -17.5 on a phone, -6.9 | 0 ms, loudest at 0.34 s | 0 / 6 / 47 / 47 |
| CueThunder | music of the Thunder film: danger, then triumph | 24 s, -22.0 LUFS, -23.4 on a phone, -11.7 | big moment 91.09 s into the recording, up to 12 s of build-up | 50 / 13 / 29 / 8 |
| BoltStrike | a bolt beside him; small sparks when played high and soft. A sharp crack with a real middle, an electric burst on top, a rolling end below | 1.6 s, -14.5 LUFS, -15.2 on a phone, -2.9 | 5 ms, loudest at 0.16 s | 1 / 15 / 62 / 23 |
| BoltHold | he holds the bolt in his fist: a Tesla coil and an arc under it, without a gap for 4 s | 4 s, -19.9 LUFS, -19.9 on a phone, -4.5 | 0 ms, loudest at 0.66 s | 0 / 0 / 13 / 87 |
| ZapDash | a dash too fast to see: electric whoosh with a zap in front | 1.3 s, -17.3 LUFS, -17.3 on a phone, -7.6 | 3 ms, loudest at 0.16 s | 2 / 1 / 25 / 72 |
| BedHangar | the hangar: machines and air of an aircraft carrier | 44.6 s, middle -27 LUFS, -24.0 on a phone, -6.3 | goes round | 4 / 27 / 61 / 8 |
| CueJets | music of the Jets film: a countdown that bursts open | 100.8 s, -18.2 LUFS, -20.8 on a phone, -6.2 | big moment 36.10 s into the recording, up to 16 s of build-up | 17 / 17 / 59 / 6 |
| RobotArm | an arm of the workshop travels and stops with a click after 0.55 s (Hit), so that Land puts the stop on the lock | 0.9 s, -19.4 LUFS, -20.1 on a phone, -6.2 | 0 ms, big moment at 0.55 s | 2 / 21 / 43 / 34 |
| ClampLock | a wing part locks: heavy metal, a latch, one bang | 1.3 s, -15.5 LUFS, -17.4 on a phone, -3.2 | 0 ms, loudest at 0.08 s | 3 / 38 / 45 / 14 |
| TurbineSpool | the turbines run up: the whine climbs for 3.2 s (Hit), a deep turbine under it | 4 s, -17.5 LUFS, -20.4 on a phone, -7.5 | 3 ms, big moment at 3.2 s | 1 / 39 / 36 / 24 |
| CountBeep | the starting lights; our own, one clean beep | 0.5 s, -19.1 LUFS, -19.1 on a phone, -13.3 | 0 ms, loudest at 0.19 s | 0 / 0 / 95 / 5 |
| Afterburner | the burners light: a burst of fire, a thruster, a deep rush that lasts | 4 s, -15.5 LUFS, -17.7 on a phone, -3.6 | 4 ms, loudest at 0.97 s | 26 / 38 / 28 / 8 |
| SonicBoom | he breaks the sound barrier: the recorded sonic booms hold nothing a phone can play, so a tonal blast and a rocket rush lie over it | 3.8 s, -13.1 LUFS, -18.8 on a phone, -0.6 | 4 ms, loudest at 0.05 s | 63 / 21 / 15 / 2 |
| BedMoon | the empty moon: a deep hum and, very soft, a crystal glow two octaves down so that a phone has something to play | 144.1 s, middle -28 LUFS, -35.0 on a phone, -10.9 | goes round | 93 / 3 / 2 / 2 |
| CueMoon | music of the Moon film: almost nothing, one warm swell | 98 s, -15.9 LUFS, -19.6 on a phone, -4.0 | big moment 12.60 s into the recording, up to 10 s of build-up | 9 / 36 / 55 / 1 |
| MoonStep | he lands in moon dust: a dull stomp in deep snow and a trickle of grains | 1.1 s, -21.8 LUFS, -26.6 on a phone, -2.1 | 0 ms, loudest at 0.02 s | 8 / 62 / 27 / 3 |
| CrystalPing | the crystals answer, up a scale; our own, a single clean glass note | 3.2 s, -17.5 LUFS, -17.5 on a phone, -9.3 | 0 ms, loudest at 0.00 s | 0 / 0 / 99 / 1 |
| CrystalGrow | crystals grow out of the ground: ice that freezes and crackles, glass tinkling low | 5.1 s, -18.1 LUFS, -18.1 on a phone, -6.2 | 49 ms, loudest at 1.96 s | 1 / 0 / 48 / 50 |
| BedStars | the sky between the stars: a high glow an octave down, wind chimes far away | 79.1 s, middle -29 LUFS, -24.4 on a phone, -11.1 | goes round | 0 / 0 / 15 / 85 |
| CueStars | music of the Stars film: wonder that grows into a full theme | 127.2 s, -17.5 LUFS, -18.3 on a phone, -6.4 | big moment 42.70 s into the recording, up to 12 s of build-up | 7 / 34 / 55 / 4 |
| StarPing | one star touched; our own celesta note, up and down the scale | 2.4 s, -18.1 LUFS, -18.1 on a phone, -9.4 | 0 ms, loudest at 0.03 s | 0 / 0 / 98 / 2 |
| StarLine | the golden line he draws from star to star: four sparkling passes that follow one another without a gap, 9 s | 9 s, -18.9 LUFS, -18.9 on a phone, -8.1 | 11 ms, loudest at 6.03 s | 0 / 0 / 10 / 90 |
| BedIce | the ice cave: tonal wind, single drops that echo | 43 s, middle -28 LUFS, -33.6 on a phone, -11.7 | goes round | 8 / 81 / 9 / 1 |
| CuePhoenix | music of the Phoenix film: tender, then soaring with choir | 44.3 s, -19.4 LUFS, -20.1 on a phone, -6.7 | big moment 49.63 s into the recording, up to 16 s of build-up | 0 / 24 / 70 / 5 |
| IceCrack | the egg cracks: a short dry crackle with a snap in front | 0.9 s, -17.0 LUFS, -17.0 on a phone, -2.5 | 2 ms, loudest at 0.19 s | 0 / 0 / 22 / 77 |
| IceBurst | the egg bursts: a block of ice shatters, a big crack, cubes rain down | 3.5 s, -16.1 LUFS, -16.6 on a phone, -2.2 | 8 ms, loudest at 0.09 s | 1 / 11 / 38 / 51 |
| IceBreath | the chick sneezes frost, his breath in the cold: a breath with a voice in it and a spray | 2 s, -19.1 LUFS, -19.1 on a phone, -6.8 | 17 ms, loudest at 0.46 s | 0 / 0 / 84 / 16 |
| PhoenixChirp | the chick: our own voice, "chee-ip"; the recorded chicks are too small or not alone | 1.1 s, -19.0 LUFS, -19.0 on a phone, -11.9 | 0 ms, loudest at 0.36 s | 0 / 0 / 19 / 81 |
| PhoenixCry | the grown phoenix calls: a large bird with a long echo, a hawk's edge over it | 4 s, -16.1 LUFS, -16.1 on a phone, -5.5 | 12 ms, loudest at 0.85 s | 0 / 0 / 80 / 20 |
| BedArcade | inside the game: the hum of an old screen | 52.5 s, middle -29 LUFS, -29.3 on a phone, -15.9 | goes round | 7 / 24 / 64 / 4 |
| CueArcade | music of the Arcade film: chip tune that opens into a wide one | 64.3 s, -19.2 LUFS, -20.7 on a phone, -7.3 | big moment 50.70 s into the recording, up to 12 s of build-up | 51 / 19 / 22 / 8 |
| ArcadeJump | he hops, as in an old game; our own | 0.3 s, -19.9 LUFS, -20.0 on a phone, -7.8 | 0 ms, loudest at 0.00 s | 0 / 0 / 88 / 12 |
| ArcadeCoin | a coin, up a scale; our own | 0.5 s, -19.0 LUFS, -19.0 on a phone, -12.3 | 0 ms, loudest at 0.01 s | 0 / 0 / 83 / 17 |
| ArcadePower | a part of the wings picked up; our own | 0.9 s, -17.5 LUFS, -17.5 on a phone, -7.0 | 0 ms, loudest at 0.11 s | 0 / 0 / 58 / 42 |
| ArcadeCount | one tick of the counter; our own | 0.1 s, -25.1 LUFS, -25.1 on a phone, -12.3 | 0 ms, loudest at 0.00 s | 0 / 0 / 84 / 16 |
| ArcadeWin | the level is won; our own, no tune of a real game | 1.9 s, -16.0 LUFS, -16.7 on a phone, -4.4 | 0 ms, loudest at 0.66 s | 0 / 26 / 49 / 25 |
| BedRavens | the dark wood: steady wind and a whispering, almost sung wind | 36.1 s, middle -28 LUFS, -21.1 on a phone, -9.0 | goes round | 40 / 2 / 54 / 4 |
| CueRavens | music of the Ravens film: tension, a breath, a blow | 108.1 s, -20.4 LUFS, -23.7 on a phone, -7.4 | big moment 32.00 s into the recording, up to 12 s of build-up | 39 / 34 / 25 / 1 |
| RavenCaw | one raven, close | 0.9 s, -19.1 LUFS, -19.1 on a phone, -8.0 | 11 ms, loudest at 0.26 s | 0 / 0 / 80 / 20 |
| RavenFlock | the flock round him: a burst of many wings, four calls, small wings close by | 4.2 s, -17.0 LUFS, -17.6 on a phone, -3.7 | 8 ms, loudest at 0.56 s | 2 / 11 / 65 / 21 |
| EyeOpen | two eyes light up in the dark: a slowed piano string and a ringing flash | 3 s, -18.0 LUFS, -18.0 on a phone, -8.7 | 3 ms, loudest at 0.18 s | 0 / 0 / 89 / 11 |
| ShadowStep | he is gone and somewhere else: a breath of air and a soft low boom | 1.6 s, -17.8 LUFS, -20.3 on a phone, -7.9 | 2 ms, loudest at 0.27 s | 24 / 35 / 40 / 0 |
| BedOlympus | high above the world: birds of the mountain, far away | 70.8 s, middle -30 LUFS, -29.0 on a phone, -14.8 | goes round | 14 / 24 / 54 / 8 |
| CueOlympus | music of the Olympus film: ceremonial brass and choir | 107.4 s, -18.9 LUFS, -20.6 on a phone, -8.0 | big moment 12.08 s into the recording, up to 11.9 s of build-up | 20 / 18 / 47 / 15 |
| TrumpetCall | the trumpets of the gate, at pitch 1, 1.26 and 1.5 a chord; our own, because no recording had one clean note | 2.6 s, -16.5 LUFS, -16.6 on a phone, -5.9 | 7 ms, loudest at 0.97 s | 0 / 0 / 94 / 6 |
| StoneTurn | heads of stone turn: rock that moves and a heavy scrape under it | 3 s, -19.1 LUFS, -22.0 on a phone, -5.7 | 5 ms, loudest at 1.01 s | 3 / 56 / 30 / 10 |
| SwordTouch | the flat of a sword on his shoulder: one touch of steel that rings on | 2.3 s, -19.0 LUFS, -19.1 on a phone, -2.5 | 0 ms, loudest at 0.01 s | 1 / 5 / 24 / 70 |
| MarbleCrack | marble cracks: a boulder splits, rock under it, chips of china | 2.4 s, -17.1 LUFS, -19.2 on a phone, -1.7 | 0 ms, loudest at 0.58 s | 12 / 27 / 57 / 4 |
| FireBowl | a bowl of fire lights: a burst, a whoosh, flames for three seconds | 3.6 s, -15.8 LUFS, -20.4 on a phone, -1.3 | 24 ms, loudest at 0.32 s | 36 / 35 / 25 / 4 |
| BedGlass | the frozen moment: one singing glass | 66.3 s, middle -30 LUFS, -25.9 on a phone, -16.8 | goes round | 0 / 0 / 100 / 0 |
| CueGlass | music of the Glass film: frozen and shimmering, then bright and rushing | 66.9 s, -15.6 LUFS, -20.6 on a phone, -4.5 | big moment 72.05 s into the recording, up to 12 s of build-up | 25 / 55 / 19 / 1 |
| GlassCrash | he flies through the window: safety glass, a smash, a long fall of splinters | 3.8 s, -14.1 LUFS, -14.5 on a phone, -0.3 | 1 ms, loudest at 0.11 s | 0 / 17 / 26 / 57 |
| GlassStep | he steps on a pane: one small clink with a little body | 0.7 s, -23.0 LUFS, -23.1 on a phone, -2.7 | 2 ms, loudest at 0.01 s | 4 / 5 / 22 / 69 |
| GlassGather | the panes fly back together; our own: ninety splinters played backwards, the last one clicks in after 2.25 s (Hit) | 3.6 s, -16.5 LUFS, -16.5 on a phone, -4.1 | 155 ms, big moment at 2.25 s | 0 / 0 / 46 / 54 |

Every part of every key:

| Key | Part | Asset id | Creator | Name | Asset length | How it plays |
|---|---|---|---|---|---|---|
| CueRainbow | 1 | 9042207810 | APMOfficial | Dawn Chorus (a) | 149.3 s | volume 1.2, from 21.92 s, to 143 s, fades in over 0.05 s |
| HarpNote | 1 | 95246433148695 | our own (tools/film_synth.py) | FilmHarpNote.wav | 2.8 s | volume 0.68 |
| SurfRide | 1 | 9120591281 | ProSoundEffects | Water Spray 1 (SFX) | 15.2 s | volume 0.89, from 7.1 s, 7.3 s long, fades in over 0.25 s, fades out over 0.6 s |
| SurfRide | 2 | 9126173729 | ProSoundEffects | Water Cutting Sailboat Maneuvers Bow Wash Cu (SFX) | 14.7 s | volume 1.1, from 0.3 s, 7.3 s long, fades in over 0.25 s, fades out over 0.6 s |
| SurfRide | 3 | 9113548779 | ProSoundEffects | Boogie Board Slide Icesnow Man Slides By 2 (SFX) | 17.9 s | volume 0.89, from 4.3 s, 7.3 s long, fades in over 0.25 s, fades out over 0.6 s |
| WaterSplash | 1 | 9120585252 | ProSoundEffects | Water Splash Big Water Splash Dive In 1 (SFX) | 3.6 s | volume 1, from 0.12 s, 2.4 s long, fades out over 0.9 s |
| WaterSplash | 2 | 9120650742 | ProSoundEffects | Wet Slides Hissing Water Pass By 8 (SFX) | 3.7 s | volume 1.4, from 1.45 s, 1.2 s long, fades out over 0.6 s |
| CueThunder | 1 | 9043171221 | APMOfficial | Battle Divine | 115.0 s | volume 0.55, from 91.04 s, to 103 s, fades in over 0.05 s |
| BoltStrike | 1 | 9126066473 | ProSoundEffects | Synth Lightning Crack Sharp Some Rolling Tai (SFX) | 4.7 s | volume 1.4, from 0.425 s, 1.6 s long, fades out over 0.8 s |
| BoltStrike | 2 | 9116277729 | ProSoundEffects | Lightning Flashes Quick Electrical Bursts 28 (SFX) | 1.6 s | volume 0.32, from 0.05 s, 0.4 s long, fades out over 0.3 s |
| BoltStrike | 3 | 9126069487 | ProSoundEffects | Synth Lightning Crack Sharp Some Rolling Tai (SFX) | 4.9 s | volume 1.2, from 0.165 s, 1.4 s long, fades out over 0.7 s |
| BoltHold | 1 | 9119992841 | ProSoundEffects | Tesla Coil 5 (SFX) | 19.9 s | volume 1.5, from 0.09 s, 4 s long, fades out over 0.25 s |
| BoltHold | 2 | 9114237736 | ProSoundEffects | Electric Arcing 7 (SFX) | 4.6 s | volume 0.52, from 0.39 s, 4 s long, fades out over 0.25 s |
| ZapDash | 1 | 9125518871 | ProSoundEffects | Electric Whoosh Bys Singles Low End Synth Bu (SFX) | 1.2 s | volume 1.4, from 0.03 s |
| ZapDash | 2 | 9118068265 | ProSoundEffects | Reactor Ignition Large Electrical Zaps 3 (SFX) | 0.9 s | volume 1.4, from 0.14 s, 0.5 s long, fades out over 0.2 s |
| BedHangar | 1 | 9112796614 | ProSoundEffects | Industrial Ambience 2 (SFX) | 44.5 s | volume 1.7, fades in over 0.25 s |
| BedHangar | 2 | 9112740168 | ProSoundEffects | Aircraft Carrier Ambience 1 (SFX) | 36.0 s | volume 2.7, fades in over 0.25 s |
| CueJets | 1 | 9045934083 | APMOfficial | Rocket Launch | 136.8 s | volume 1.2, from 36 s, to 129.5 s, fades in over 0.05 s |
| RobotArm | 1 | 9118329245 | ProSoundEffects | Robot Servo 6 (SFX) | 2.1 s | volume 1.7, from 1.51 s |
| RobotArm | 2 | 9125925349 | ProSoundEffects | Servo Shut Off Giant Machine Mechanical Quic (SFX) | 3.0 s | volume 0.58, from 0.1 s, 0.85 s long, fades out over 0.4 s |
| ClampLock | 1 | 9116673678 | ProSoundEffects | Metal Impact Heavy Clunking Hits Scraping 1 (SFX) | 1.5 s | volume 0.36, 0.8 s long, fades out over 0.35 s |
| ClampLock | 2 | 9116728377 | ProSoundEffects | Metal Latches 1 (SFX) | 1.2 s | volume 1.2 |
| ClampLock | 3 | 9118478749 | ProSoundEffects | Robot Transform Metal Bangs Clunks 6 (SFX) | 1.1 s | volume 0.36, from 0.055 s, 0.5 s long, fades out over 0.2 s |
| TurbineSpool | 1 | 9119612428 | ProSoundEffects | Stealth Boat Ignition 11 (SFX) | 8.9 s | volume 0.94, from 1.2 s, 4 s long, fades out over 0.6 s |
| TurbineSpool | 2 | 9125772427 | ProSoundEffects | Pod Slow Turbine Wind Up To Big Blast Whine  (SFX) | 9.4 s | volume 0.66, from 1.6 s, 4 s long, fades out over 0.6 s |
| CountBeep | 1 | 90961854725682 | our own (tools/film_synth.py) | FilmBeep.wav | 0.5 s | volume 0.32 |
| Afterburner | 1 | 9114429740 | ProSoundEffects | Fire Burst 5 (SFX) | 8.8 s | volume 0.7, from 0.265 s, 4 s long, fades out over 2.2 s |
| Afterburner | 2 | 9120007971 | ProSoundEffects | Thruster Blast 21 (SFX) | 2.0 s | volume 0.56, from 0.215 s, 1.4 s long, fades out over 0.5 s |
| Afterburner | 3 | 9125975411 | ProSoundEffects | Spaceship Blast Off Big Low End Blast And Aw (SFX) | 8.3 s | volume 1.8, from 0.35 s, 4 s long, fades out over 2 s |
| SonicBoom | 1 | 86235382347768 | APMOfficial | Boom Sonic Boom | 6.0 s | volume 0.74, from 0.06 s, 3.8 s long, fades out over 1.8 s |
| SonicBoom | 2 | 9045206973 | APMOfficial | Rocket Punch Tonal Blast | 7.7 s | volume 0.59, from 0.165 s, 1.6 s long, fades out over 0.8 s |
| SonicBoom | 3 | 9125975400 | ProSoundEffects | Spaceship Blast Off Big Low End Blast And Aw (SFX) | 13.1 s | volume 2.2, from 0.785 s, 3.8 s long, fades out over 1.8 s |
| BedMoon | 1 | 9112777512 | ProSoundEffects | Energy Presence 2 (SFX) | 46.8 s | volume 1.1, fades in over 0.25 s |
| BedMoon | 2 | 9125602541 | ProSoundEffects | Heavenly Harmonic Presence Glowing Crystal R (SFX) | 36.0 s | volume 0.45, pitch 0.25, fades in over 0.25 s |
| CueMoon | 1 | 9044924006 | APMOfficial | Weightless Serenity - No Piano | 110.5 s | volume 3, from 12.5 s, to 101.5 s, fades in over 0.05 s |
| MoonStep | 1 | 9125965076 | ProSoundEffects | Snow Impact Big Hits Semi- Deep Stomping Jum (SFX) | 1.2 s | volume 1.1, from 0.535 s, 0.6 s long, fades out over 0.25 s |
| MoonStep | 2 | 9113246174 | ProSoundEffects | Bag Dull Sprinkling Impact 1 (SFX) | 1.3 s | volume 0.95, 1.1 s long, fades out over 0.5 s |
| CrystalPing | 1 | 83454718164715 | our own (tools/film_synth.py) | FilmGlassPing.wav | 3.2 s | volume 0.48 |
| CrystalGrow | 1 | 9125611291 | ProSoundEffects | Ice Freeze Large Piece Crackles Liquid Nitro (SFX) | 5.9 s | volume 0.39, from 0.28 s, 5 s long, fades in over 0.2 s, fades out over 1.2 s |
| CrystalGrow | 2 | 9125611312 | ProSoundEffects | Ice Freeze Large Piece Crackles Liquid Nitro (SFX) | 6.3 s | volume 0.39, pitch 0.7, from 0.2 s, 5 s long, fades out over 1.2 s |
| CrystalGrow | 3 | 9114618930 | ProSoundEffects | Glass Tinks 3 (SFX) | 4.1 s | volume 2.4, pitch 0.8, from 0.05 s |
| BedStars | 1 | 9125602729 | ProSoundEffects | Heavenly Harmonic Presence Glowing Crystal R (SFX) | 39.5 s | volume 0.6, pitch 0.5, fades in over 0.25 s |
| BedStars | 2 | 9120749909 | ProSoundEffects | Wind Chimes 2 (SFX) | 43.2 s | volume 2.4, from 3.8 s, to 42.21 s, fades in over 0.25 s |
| CueStars | 1 | 1840017377 | APMOfficial | The Secret Miracle | 169.8 s | volume 1.8, from 42.6 s, to 123 s, fades in over 0.05 s |
| StarPing | 1 | 97308967610273 | our own (tools/film_synth.py) | FilmStarPing.wav | 2.4 s | volume 0.49 |
| StarLine | 1 | 9125635667 | ProSoundEffects | Magical Exit Sparkling Pass Bys Clinking Chi (SFX) | 4.6 s | volume 0.77, from 0.15 s, fades out over 0.8 s |
| StarLine | 2 | 9125635649 | ProSoundEffects | Magical Exit Sparkling Pass Bys Clinking Chi (SFX) | 3.6 s | volume 0.77, 1.9 s later, from 0.1 s |
| StarLine | 3 | 9125635247 | ProSoundEffects | Magical Exit Sparkling Pass Bys Clinking Chi (SFX) | 3.8 s | volume 0.77, 3.8 s later, from 0.1 s |
| StarLine | 4 | 9125635442 | ProSoundEffects | Magical Exit Sparkling Pass Bys Clinking Chi (SFX) | 3.5 s | volume 0.77, 5.6 s later, from 0.1 s |
| BedIce | 1 | 9113732233 | ProSoundEffects | Cavernous Winds Empty Eerie Gusts Tonal 3 (SFX) | 43.0 s | volume 1.7, fades in over 0.25 s |
| BedIce | 2 | 9120526768 | ProSoundEffects | Water Drip Single Drops Into Tin Bucket 4 (SFX) | 30.3 s | volume 0.61, from 1.8 s, to 28.5 s, fades in over 0.25 s |
| BedIce | 3 | 9112903101 | ProSoundEffects | Water Drip Single Drops Into Tin Bucket 7 (SFX) | 21.1 s | volume 0.7, from 2.8 s, to 19.46 s, fades in over 0.25 s |
| CuePhoenix | 1 | 1837460166 | APMOfficial | A Place for Hope Part 1 | 93.7 s | volume 1.2, from 49.53 s, to 75 s, fades in over 0.05 s |
| IceCrack | 1 | 9114858588 | ProSoundEffects | Ice Crackle Large Block Cracks 3 (SFX) | 3.7 s | volume 0.94, from 0.31 s, 0.9 s long, fades out over 0.35 s |
| IceCrack | 2 | 9114856749 | ProSoundEffects | Ice Block Drop To Concrete Shatter 9 (SFX) | 1.4 s | volume 0.94, from 0.465 s, 0.5 s long, fades out over 0.2 s |
| IceBurst | 1 | 9114856215 | ProSoundEffects | Ice Block Drop To Concrete Shatter 2 (SFX) | 2.0 s | volume 1.3, from 0.325 s, 1.5 s long, fades out over 0.5 s |
| IceBurst | 2 | 9114858605 | ProSoundEffects | Ice Crackle Large Block Cracks 2 (SFX) | 5.6 s | volume 0.57, from 0.93 s, 1.1 s long, fades out over 0.6 s |
| IceBurst | 3 | 9114863531 | ProSoundEffects | Ice Cubes Fall Dropping To Floor 6 (SFX) | 5.0 s | volume 0.67, 0.06 s later, from 0.42 s, 3.4 s long, fades out over 1.4 s |
| IceBreath | 1 | 9113802218 | ProSoundEffects | Choral Wind Exhale Breath Eerie 1 (SFX) | 3.7 s | volume 2.4, from 1.76 s |
| IceBreath | 2 | 9113045715 | ProSoundEffects | Aerosol Spray Can 4 (SFX) | 2.3 s | volume 0.85, pitch 0.75, from 0.03 s, 1.3 s long, fades out over 1.1 s |
| PhoenixChirp | 1 | 139670743092849 | our own (tools/film_synth.py) | FilmChick.wav | 1.1 s | volume 0.38 |
| PhoenixCry | 1 | 9117889959 | ProSoundEffects | Prehistoric Bird 1 (SFX) | 4.1 s | volume 2.3, from 0.15 s |
| PhoenixCry | 2 | 9125598512 | ProSoundEffects | Hawk Bird Screeching Calls Long Whining Sque (SFX) | 2.4 s | volume 0.82, from 0.17 s, 1.3 s long, fades out over 0.4 s |
| BedArcade | 1 | 9112889325 | ProSoundEffects | Transformer Hum 3 (SFX) | 52.5 s | volume 3, fades in over 0.25 s |
| BedArcade | 2 | 9112889082 | ProSoundEffects | Transformer Hum 1 (SFX) | 36.0 s | volume 3, pitch 2, fades in over 0.25 s |
| CueArcade | 1 | 9045964744 | APMOfficial | Playfully Determined | 114.9 s | volume 0.9, from 50.6 s, to 91 s, fades in over 0.05 s |
| ArcadeJump | 1 | 81164860564229 | our own (tools/film_synth.py) | FilmGameJump.wav | 0.2 s | volume 0.57 |
| ArcadeCoin | 1 | 79396549862108 | our own (tools/film_synth.py) | FilmGameCoin.wav | 0.5 s | volume 0.34 |
| ArcadePower | 1 | 80767869446522 | our own (tools/film_synth.py) | FilmGamePower.wav | 0.8 s | volume 0.63 |
| ArcadeCount | 1 | 121493807525299 | our own (tools/film_synth.py) | FilmGameCount.wav | 0.1 s | volume 0.34 |
| ArcadeWin | 1 | 127160824222407 | our own (tools/film_synth.py) | FilmGameWin.wav | 1.9 s | volume 0.85 |
| BedRavens | 1 | 9114228774 | ProSoundEffects | Eerie Wind Constant 1 (SFX) | 36.0 s | volume 1.3, fades in over 0.25 s |
| BedRavens | 2 | 9125440168 | ProSoundEffects | Choral Wind Eerie Vocal Whisper Wind Ghosts  (SFX) | 34.5 s | volume 8, from 0.2 s, to 34.1 s, fades in over 0.25 s |
| CueRavens | 1 | 1837116989 | APMOfficial | As the Crow Flies | 140.0 s | volume 1, from 31.9 s, to 124 s, fades in over 0.05 s |
| RavenCaw | 1 | 9118066675 | ProSoundEffects | Raven 7 (SFX) | 1.3 s | volume 1.6, from 0.17 s, 0.9 s long, fades out over 0.3 s |
| RavenFlock | 1 | 9125738421 | ProSoundEffects | Pigeon Surges Sudden Bursts Of Birds Flying  (SFX) | 8.4 s | volume 3, from 0.57 s, 4.2 s long, fades out over 1.5 s |
| RavenFlock | 2 | 9118067223 | ProSoundEffects | Raven Bird Interior Raucous Squawking 1 (SFX) | 3.5 s | volume 0.67, from 0.31 s |
| RavenFlock | 3 | 9125386819 | ProSoundEffects | Bat Noises Bursts Of Wings Flapping Fast Awa (SFX) | 5.5 s | volume 4, from 0.2 s, 3.6 s long, fades out over 1.2 s |
| EyeOpen | 1 | 9117326506 | ProSoundEffects | Piano Trails Slowed String Impacts Vibrato 1 (SFX) | 4.3 s | volume 1.1, from 0.21 s, 3 s long, fades out over 1.2 s |
| EyeOpen | 2 | 9114365483 | ProSoundEffects | Eye Flash Ringing Pass By 6 (SFX) | 2.3 s | volume 1.5, from 0.75 s, 1.3 s long, fades out over 0.3 s |
| ShadowStep | 1 | 9113080102 | ProSoundEffects | Airy Pass By Fast Breathing Rush Of Air 2 (SFX) | 2.4 s | volume 1, from 0.44 s, 1.4 s long, fades out over 0.6 s |
| ShadowStep | 2 | 9125404609 | ProSoundEffects | Boom Pass By Subtle Low End Five Variations  (SFX) | 3.9 s | volume 3.1, from 0.17 s, 1.6 s long, fades out over 0.8 s |
| BedOlympus | 1 | 9112832297 | ProSoundEffects | Mountain Birds 2 (SFX) | 40.2 s | volume 9.3, fades in over 0.25 s |
| BedOlympus | 2 | 9113444532 | ProSoundEffects | Birds Peaceful 2 (SFX) | 70.8 s | volume 8.8, fades in over 0.25 s |
| CueOlympus | 1 | 9043656044 | APMOfficial | Olympic Victory | 119.4 s | volume 0.8, from 11.98 s, to 30.4 s, fades in over 0.05 s |
| TrumpetCall | 1 | 140040910991452 | our own (tools/film_synth.py) | FilmTrumpet.wav | 2.6 s | volume 0.76 |
| StoneTurn | 1 | 9118656994 | ProSoundEffects | Rock Movement 21 (SFX) | 5.3 s | volume 1.4, from 1.05 s, 3 s long, fades out over 0.8 s |
| StoneTurn | 2 | 9125883658 | ProSoundEffects | Rock Scrape On Concrete Constant Dragging Dr (SFX) | 3.4 s | volume 1.4, from 0.75 s, 3 s long, fades out over 0.8 s |
| SwordTouch | 1 | 9119747138 | ProSoundEffects | Sword Impact 202 (SFX) | 1.3 s | volume 0.96, from 0.055 s, 0.55 s long, fades out over 0.2 s |
| SwordTouch | 2 | 9116224192 | ProSoundEffects | Large Metal Triangle Single Ringing Hits 8 (SFX) | 2.3 s | volume 0.48 |
| MarbleCrack | 1 | 9118585250 | ProSoundEffects | Rock Cracks Big Boulder Hits 4 (SFX) | 3.2 s | volume 0.98, 2.4 s long, fades out over 0.9 s |
| MarbleCrack | 2 | 9118582588 | ProSoundEffects | Rock Crack 3 (SFX) | 3.7 s | volume 2.7, from 0.93 s, 2.2 s long, fades out over 0.8 s |
| MarbleCrack | 3 | 9117653543 | ProSoundEffects | Plate Break Concrete Floor 9 (SFX) | 2.8 s | volume 0.98, from 0.3 s, 1 s long, fades out over 0.4 s |
| FireBowl | 1 | 9117984812 | ProSoundEffects | Pyro Fire Ball Burst 1 (SFX) | 3.0 s | volume 1.1, from 0.23 s |
| FireBowl | 2 | 9114447022 | ProSoundEffects | Fire Whoosh 19 (SFX) | 1.3 s | volume 1.1, from 0.1 s |
| FireBowl | 3 | 9114432358 | ProSoundEffects | Fire Burst 11 (SFX) | 5.9 s | volume 0.64, from 0.375 s, 3.6 s long, fades out over 1.6 s |
| BedGlass | 1 | 1840048588 | APMOfficial | Glass Drone (b) | 84.1 s | volume 0.85, from 17.8 s, to 55.8 s, fades in over 0.25 s |
| CueGlass | 1 | 9038549837 | APMOfficial | Frozen in Time (a) | 138.8 s | volume 2, from 71.95 s, to 115.5 s, fades in over 0.05 s |
| GlassCrash | 1 | 9118763010 | ProSoundEffects | Safety Glass 1 (SFX) | 5.0 s | volume 1.5, from 0.82 s, 3.8 s long, fades out over 1.6 s |
| GlassCrash | 2 | 9114615186 | ProSoundEffects | Glass Smashes 1 (SFX) | 2.9 s | volume 1, from 0.165 s |
| GlassCrash | 3 | 9114590265 | ProSoundEffects | Glass Break 2 (SFX) | 5.0 s | volume 0.89, from 0.032 s, 3.4 s long, fades out over 1 s |
| GlassStep | 1 | 9114597147 | ProSoundEffects | Glass Clinks 30 (SFX) | 0.7 s | volume 1.8, from 0.064 s |
| GlassStep | 2 | 9114610597 | ProSoundEffects | Glass Pot Set Down 3 (SFX) | 0.7 s | volume 2.9, from 0.087 s |
| GlassGather | 1 | 73107199211205 | our own (tools/film_synth.py) | FilmGlassGather.wav | 3.6 s | volume 0.9 |

Checked: `film_mix.py holes` finds no hole in any music or loop and no late start; `check_sound_lengths.py`: every sound loads, none is longer than its MaxSeconds; all ten films were mixed offline from the calls in their own modules (tools/film_mix.py; without the few calls whose second is only worked out while the film runs, mostly repeated notes), the loudest peak is 0.2 dB over full scale for an instant (Ravens at 17.3 s, not one of these keys), all others under it. The big moments of the music were measured on the full recordings. Not checked: nobody has listened, and `audio_check.py` (it starts Play) was left to the coordinator.

Weaker than the rest: a sonic boom is all bass, so on a phone most of SonicBoom is the blast laid over it; the mountain birds of BedOlympus were recorded very quietly and are lifted a lot, their own hiss with them; TrumpetCall and PhoenixChirp are synthesised and sound a little like it.

Our own twelve were saved for measuring in the wrong number format at first, which gave them volumes in the thousands (Roblox stops at 10, so they were far too loud). That stood in the place on 2026-12-23 from 23:27 to 2026-12-24 00:43; what was filmed or measured with sound in that time has to be done again. Since then no volume of these keys is over 10.

## The last four pairs of wings (2026-12-25)

Films 13 to 16 (docs/SET_FILMS.md), done the same way as the ten above: measured and mixed with the films' other sounds offline, heard by nobody yet. No two films share a piece of music or a bed, and no other key uses one of them.

**Sandglass.** "Sahara Express (A)" (APM), drums at 151 beats a minute. From 51 s to 64 s it runs on without its bass: that is the sneaking and the run through the doors. All of it comes back with a crash at 63.96 s, when time goes on.

**World Tree.** "Dance Of The Elves" (APM). It keeps 120 beats a minute to within a few hundredths of a second, which is the beat the film is cut on, so the mushroom drums fall on its beats. The cymbal and the full tune at 71.72 s land with him. It is in C and A minor, the drums play in A minor.

**Starsea.** "All Good Things" (APM, Bruton TV Series): "jolly whistle melodies with bouncy ukulele, playful piano". It thins out for two seconds (a lift fills them) and the whole band is back at 88.50 s, at the leap out of the water.

**First Light.** "Rebirth - Orchestra & Choir Only" (APM): twenty-three hushed seconds, a held breath (a lift keeps it from becoming a hole), and the whole choir and orchestra at 23.50 s, as the sun comes free.

| Key | For what, and why these | As heard: longest, loudest 400 ms, the same on a phone, peak (dBFS) | Attack, big moment | Under 80 Hz / to 250 / to 2000 / above, % |
|---|---|---|---|---|
| BedTomb | the tomb: wind that whistles over sand, a low draught in the halls under it | 36 s, middle -32 LUFS, -32.7 on a phone, -15.8 | goes round | 14 / 57 / 28 / 0 |
| CueTomb | music of the Sandglass film: a desert rush on drums; the bass drops out while he sneaks and runs, and all of it is back when time goes on | 92.2 s, -20.4 LUFS, -22.8 on a phone, -7.1 | big moment 63.96 s into the recording, up to 12 s of build-up | 44 / 25 / 24 / 7 |
| SandPour | sand runs into the hall: a slide down a dune, falling grains over it | 2.4 s, -21.6 LUFS, -21.7 on a phone, -10.4 | 0 ms, loudest at 0.88 s | 0 / 6 / 46 / 48 |
| CogTurn | the floor turns on its great cog: a ship's wheel ratchet, a large gear, one deep clunk | 2.2 s, -20.6 LUFS, -21.9 on a phone, -8.9 | 0 ms, loudest at 0.42 s | 6 / 35 / 41 / 17 |
| BedGrove | the forest at night: drops, crickets, frogs at a creek | 56 s, middle -32 LUFS, -29.1 on a phone, -10.2 | goes round | 3 / 9 / 16 / 72 |
| CueGrove | music of the World Tree film: a light elf dance at exactly 120 beats a minute, the beat the film is cut on | 17.5 s, -15.7 LUFS, -16.3 on a phone, -4.5 | big moment 71.72 s into the recording, up to 12 s of build-up | 1 / 16 / 81 / 2 |
| MushroomDrum | the mushrooms as drums: our own ceremony drum tuned to A in two octaves and, soft, our own star note on the same A for phones. No jitter: it plays a tune | 0.7 s, -18.6 LUFS, -23.1 on a phone, -2.7 | 0 ms, loudest at 0.02 s | 1 / 65 / 34 / 0 |
| LightChirp | the small lights answer: our own chick call, higher and softer, with a tiny bell | 0.8 s, -20.2 LUFS, -20.2 on a phone, -12.9 | 0 ms, loudest at 0.07 s | 0 / 0 / 23 / 77 |
| LeafRush | he brushes through leaves: palm fronds that swish by and a crunchy rustle | 1.9 s, -18.0 LUFS, -18.0 on a phone, -4.3 | 0 ms, loudest at 0.28 s | 0 / 2 / 33 / 65 |
| BedLagoon | the lagoon: water that laps at a jetty, surf and gulls far away | 52.7 s, middle -33 LUFS, -26.5 on a phone, -6.5 | goes round | 11 / 12 / 63 / 15 |
| CueLagoon | music of the Starsea film: whistling, ukulele and piano, lazy and funny, then the whole band | 39.6 s, -17.9 LUFS, -19.7 on a phone, -7.0 | big moment 88.50 s into the recording, up to 14 s of build-up | 19 / 27 / 45 / 9 |
| RodCreak | the rod bends: a bow that is drawn, a rope that creaks | 2.3 s, -21.0 LUFS, -21.5 on a phone, -4.5 | 1 ms, loudest at 0.78 s | 0 / 7 / 53 / 40 |
| LineRun | the line runs out: a fishing reel | 1.7 s, -19.9 LUFS, -19.9 on a phone, -9.2 | 0 ms, loudest at 0.13 s | 0 / 0 / 4 / 96 |
| BubbleRise | bubbles that rise, small ones and a big gurgle | 1.9 s, -18.8 LUFS, -20.4 on a phone, -6.7 | 0 ms, loudest at 0.61 s | 0 / 21 / 78 / 0 |
| FishCall | the old fish speaks: a contrabass clarinet that plays a whale, a low flutter under it | 2.8 s, -19.4 LUFS, -19.9 on a phone, -8.9 | 0 ms, loudest at 0.76 s | 1 / 4 / 94 / 1 |
| BedDawn | the dark before the first morning: a soft, slow wind | 21.6 s, middle -30 LUFS, -31.9 on a phone, -14.5 | goes round | 11 / 66 / 22 / 0 |
| CueDawn | music of the First Light film: hushed voices and strings, a held breath, then the whole choir and orchestra | 57.3 s, -19.1 LUFS, -19.5 on a phone, -8.2 | big moment 23.50 s into the recording, up to 13 s of build-up | 0 / 16 / 77 / 8 |
| RopePull | he pulls the rope of the sun: a rope that stretches, a creak on it | 1.9 s, -20.5 LUFS, -22.6 on a phone, -7.6 | 1 ms, loudest at 0.23 s | 0 / 32 / 48 / 20 |

Every part of every key:

| Key | Part | Asset id | Creator | Name | Asset length | How it plays |
|---|---|---|---|---|---|---|
| BedTomb | 1 | 9118747524 | ProSoundEffects | Rumble Ambience Interior Wind Turbo Shaft 2 (SFX) | 36.0 s | volume 1.3, fades in over 0.25 s |
| BedTomb | 2 | 9114057104 | ProSoundEffects | Desert Wind Whistley Light Gusts 1 (SFX) | 37.4 s | volume 10, from 3.73 s, goes back at 30.21 s, fades in over 0.25 s |
| CueTomb | 1 | 1840486625 | APMOfficial | Sahara Express (A) | 156.1 s | volume 1.2, from 63.86 s, to 147.5 s, fades in over 0.05 s |
| SandPour | 1 | 9118770932 | ProSoundEffects | Sand Slide 4 (SFX) | 13.3 s | volume 1.9, from 0.38 s, 2.4 s long, fades out over 1.7 s |
| SandPour | 2 | 9118029577 | ProSoundEffects | Raining Sand 2 (SFX) | 5.4 s | volume 3.6, from 1 s, 2.4 s long, fades out over 1.7 s |
| CogTurn | 1 | 9119077661 | ProSoundEffects | Ships Wheel 2 (SFX) | 4.5 s | volume 0.35, from 0.34 s, 2.2 s long, fades out over 0.8 s |
| CogTurn | 2 | 9116221175 | ProSoundEffects | Large Gear Ratchet Short Turns Whir 1 (SFX) | 7.3 s | volume 1.3, from 2.78 s, 2.2 s long, fades out over 0.8 s |
| CogTurn | 3 | 9114577367 | ProSoundEffects | Giant Mechanical Clunks Heavy 3 (SFX) | 11.4 s | volume 3, pitch 1.3, from 4.4 s, 2.2 s long, fades out over 1 s |
| BedGrove | 1 | 9112810704 | ProSoundEffects | Jungle Night 2 (SFX) | 56.0 s | volume 9, fades in over 0.25 s |
| BedGrove | 2 | 9113996155 | ProSoundEffects | Creek Night Water Flowing Softly 1 (SFX) | 41.9 s | volume 1.1, from 2 s, goes back at 24 s, fades in over 0.25 s |
| CueGrove | 1 | 1840218247 | APMOfficial | Dance Of The Elves | 89.1 s | volume 1.7, from 71.62 s, to 83.6 s, fades in over 0.05 s |
| MushroomDrum | 1 | 126941153454766 | our own (tools/film_synth.py) | the sound of CeremonyDrum | 0.6 s | volume 0.7, pitch 1.25 |
| MushroomDrum | 2 | 126941153454766 | our own (tools/film_synth.py) | the sound of CeremonyDrum | 0.6 s | volume 0.45, pitch 2.5 |
| MushroomDrum | 3 | 97308967610273 | our own (tools/film_synth.py) | the sound of StarPing | 2.4 s | volume 0.2, pitch 0.63, 0.7 s long, fades out over 0.6 s |
| LightChirp | 1 | 139670743092849 | our own (tools/film_synth.py) | the sound of PhoenixChirp | 1.1 s | volume 0.3, pitch 1.33 |
| LightChirp | 2 | 97308967610273 | our own (tools/film_synth.py) | the sound of StarPing | 2.4 s | volume 0.2, pitch 2.52, 0.8 s long, fades out over 0.6 s |
| LeafRush | 1 | 9120957949 | ProSoundEffects | Wood Scrape Dried Palm Fronds Swishing By 3 (SFX) | 2.3 s | volume 1.2, from 0.42 s |
| LeafRush | 2 | 9114576499 | ProSoundEffects | Giant Leaves 7 (SFX) | 2.2 s | volume 1.6, from 1.22 s |
| BedLagoon | 1 | 9120571364 | ProSoundEffects | Water Lap Deep Glugs 2 (SFX) | 57.8 s | volume 1.7, from 5.05 s, goes back at 48.34 s, fades in over 0.25 s |
| BedLagoon | 2 | 9113592145 | ProSoundEffects | British Surf Birds 6 (SFX) | 36.0 s | volume 0.5, fades in over 0.25 s |
| CueLagoon | 1 | 9039987814 | APMOfficial | All Good Things | 128.0 s | volume 1, from 88.4 s, to 119.5 s, lifted from 85 s to 87.5 s up to 4 times, fades in over 0.05 s |
| RodCreak | 1 | 9125405388 | ProSoundEffects | Bow Stretches Wood Creaking Ripping Tearing  (SFX) | 2.4 s | volume 1, from 0.14 s |
| RodCreak | 2 | 9118709336 | ProSoundEffects | Rope 3 (SFX) | 2.5 s | volume 1.5, from 0.4 s |
| LineRun | 1 | 9114451373 | ProSoundEffects | Fishing Reel 14 (SFX) | 3.3 s | volume 0.85, from 0.55 s, 1.7 s long, fades out over 0.7 s |
| BubbleRise | 1 | 9125409816 | ProSoundEffects | Bubbles Small Underwater Above Water Quality (SFX) | 4.3 s | volume 1.2, from 0.42 s, 1.9 s long, fades out over 1 s |
| BubbleRise | 2 | 9125408740 | ProSoundEffects | Bubble Magic Many Gurgly Floating By Very We (SFX) | 2.7 s | volume 0.6, from 0.36 s, 1.9 s long, fades out over 1 s |
| FishCall | 1 | 9125456190 | ProSoundEffects | Contrabass Clarinet Simulated Whale Sounds 1 (SFX) | 2.3 s | volume 0.9, pitch 0.75, from 0.18 s |
| FishCall | 2 | 9113906939 | ProSoundEffects | Contrabass Clarinet Simulated Whale Sounds 1 (SFX) | 4.9 s | volume 2, pitch 0.9, from 0.6 s, 2.6 s long, fades out over 1.2 s |
| BedDawn | 1 | 9114574159 | ProSoundEffects | Ghost Wind Slow Build And Decay Swirling 2 (SFX) | 21.6 s | volume 3.4, fades in over 0.25 s |
| CueDawn | 1 | 1845206779 | APMOfficial | Rebirth - Orchestra & Choir Only | 80.7 s | volume 0.95, from 23.4 s, to 43.2 s, lifted from 20 s to 23.2 s up to 4.5 times, fades in over 0.05 s |
| RopePull | 1 | 9118720191 | ProSoundEffects | Rope Stretch 1 (SFX) | 2.6 s | volume 0.8, from 0.7 s |
| RopePull | 2 | 9118709226 | ProSoundEffects | Rope 1 (SFX) | 1.9 s | volume 1.3, from 0.04 s |

## The small sounds of the new cutscenes (2026-12-24)

Thirty-five small, mostly comic sounds the new cutscenes still lacked. Twenty-seven are our own (tools/film_synth.py: soft edges, nothing shrill, each checked there), eight come from five recordings of Pro Sound Effects. Nobody here can hear: they were chosen by description, measured (tools/film_mix.py) and set beside the finished small sounds: bodies and small things at -20 to -25 LUFS (FeatherFlutter, SwordTouch, GlassStep), the few that are the joke of their picture up to -16.

| Key | For what, and why these | As heard: longest, loudest 400 ms, the same on a phone, peak (dBFS) | Attack, big moment | Under 80 Hz / to 250 / to 2000 / above, % |
|---|---|---|---|---|
| HueSplat | land 2: a stain of colour hits the lens, twice: a wet smack, a soft plop, three small bubbles | 0.3 s, -23.1 LUFS, -26.3 on a phone, -6.7 | 0 ms, loudest at 0.00 s | 0 / 38 / 60 / 2 |
| HairFizz | land 3: his hair stands on end after the lightning: small crackles that thin out; loud enough to come out from under the thunder | 0.9 s, -19.0 LUFS, -19.0 on a phone, -3.0 | 0 ms, loudest at 0.08 s | 0 / 0 / 9 / 91 |
| MoonBoing | land 5: the moon's ground springs him up: a deep rubber string, "boi-oi-oing" | 0.8 s, -18.9 LUFS, -25.4 on a phone, -3.9 | 0 ms, loudest at 0.01 s | 1 / 75 / 24 / 0 |
| CrabSnap | land 6: the crab's claw, two hard shells | 0.3 s, -19.9 LUFS, -19.9 on a phone, -1.9 | 0 ms, loudest at 0.10 s | 0 / 0 / 81 / 18 |
| TeethChatter | the ice wings' tree film: his teeth chatter, three shivers of small dry clicks; takes the place of twelve TimingTicks | 1.4 s, -24.1 LUFS, -24.4 on a phone, -2.9 | 4 ms, loudest at 1.01 s | 1 / 4 / 86 / 9 |
| StoneSkip | falling star, second ending: he skips over the grass like a flat stone; the film plays every hop higher (Pitch) | 0.4 s, -20.3 LUFS, -22.1 on a phone, -2.9 | 0 ms, loudest at 0.01 s | 0 / 17 / 83 / 0 |
| DizzyStars | the same: stars go round his head, a music box from ear to ear, D major | 1.8 s, -22.1 LUFS, -22.1 on a phone, -13.9 | 0 ms, loudest at 0.00 s | 0 / 0 / 99 / 1 |
| SmallCough | falling star, last ending: he coughs up soot, twice | 0.3 s, -20.8 LUFS, -20.9 on a phone, -3.9 | 0 ms, loudest at 0.01 s | 0 / 0 / 94 / 6 |
| StarWhistle | the same: a star falls out of the sky; its Hit is where it is down, so Land puts that on the split | 2.2 s, -19.9 LUFS, -20.0 on a phone, -12.7 | 7 ms, big moment at 1.85 s | 0 / 0 / 100 / 0 |
| CeremonyDrum | the Olympus film: every second one of his steps; takes the place of a soft HitSub, which a phone hardly plays | 0.6 s, -20.4 LUFS, -31.6 on a phone, -6.7 | 0 ms, loudest at 0.02 s | 2 / 90 / 7 / 0 |
| IceSkate | land 8: three strokes of a blade, then one long glide that runs out by itself | 2.4 s, -21.7 LUFS, -21.7 on a phone, -10.9 | 0 ms, loudest at 0.80 s | 0 / 0 / 8 / 92 |
| ScanSweep | land 9: the grid of light goes over him from top to toe | 0.9 s, -21.1 LUFS, -21.7 on a phone, -11.0 | 4 ms, loudest at 0.59 s | 0 / 11 / 87 / 2 |
| FingerFlick | land 11: the giant finger flicks him off; Whack is the push, this is the nail | 0.2 s, -21.3 LUFS, -22.4 on a phone, -0.7 | 0 ms, loudest at 0.00 s | 0 / 29 / 66 / 5 |
| WoodCreak | the pet tree, second film: a bough bends | 0.5 s, -23.9 LUFS, -25.3 on a phone, -12.6 | 12 ms, loudest at 0.12 s | 1 / 9 / 90 / 1 |
| LeafGiggle | the same: the tree giggles, five shakes at the pace its picture shakes (8.6 a second) | 0.7 s, -22.1 LUFS, -22.1 on a phone, -6.3 | 1 ms, loudest at 0.03 s | 0 / 0 / 46 / 54 |
| GiantSneeze | falling star, second opening: "hah... haaah...", a held moment, "TCHOO"; Hit is the sneeze. The gap before it lies on the film's held breath. Takes the place of BreathIn and MonsterRoar | 2.0 s, -16.5 LUFS, -18.1 on a phone, -1.9 | 39 ms, big moment at 1.08 s | 10 / 18 / 68 / 5 |
| TeethClack | falling star, the hunt: the monster's jaws shut; played Over, or the held breath 0.03 s later would dim it | 0.4 s, -19.3 LUFS, -23.1 on a phone, -0.7 | 0 ms, loudest at 0.00 s | 11 / 53 / 35 / 0 |
| HeelSkid | the workshop's speed film: he brakes on his heels in the grass | 0.6 s, -20.2 LUFS, -20.4 on a phone, -7.4 | 0 ms, loudest at 0.06 s | 0 / 9 / 74 / 17 |
| MetalNod | the hall film: the golden giant nods, a groan down and a higher one up, 0.4 s each like his head | 1.1 s, -20.0 LUFS, -25.9 on a phone, -8.5 | 36 ms, loudest at 0.61 s | 4 / 67 / 29 / 0 |
| GlassTap | the workshop's speed film: he knocks on the lens. One tap; the film has two, 0.13 s apart. The recording's last knock, so that it can ring out | 1.0 s, -23.9 LUFS, -28.1 on a phone, -2.3 | 16 ms, loudest at 0.02 s | 2 / 61 / 33 / 3 |
| PillowPat | falling star, second opening: he pats the giant's nose like a pillow | 0.3 s, -23.9 LUFS, -27.6 on a phone, -6.4 | 6 ms, loudest at 0.09 s | 7 / 52 / 38 / 3 |
| FeatherPat | land 7: he pats out his burning feather; the pillow, played higher and shorter | 0.2 s, -24.4 LUFS, -27.0 on a phone, -5.6 | 4 ms, loudest at 0.07 s | 1 / 48 / 46 / 5 |
| LeafPat | the pet tree, second film: a tap on a tuft of leaves | 0.3 s, -24.9 LUFS, -25.1 on a phone, -0.9 | 6 ms, loudest at 0.02 s | 0 / 4 / 57 / 39 |
| BreathPuff | the fire wings' tree film: he blows on the ember | 0.6 s, -22.9 LUFS, -22.9 on a phone, -10.6 | 9 ms, loudest at 0.05 s | 0 / 0 / 56 / 44 |
| Pfff | the pet tree, third film: he blows a leaf away; the same breath, quicker | 0.5 s, -23.0 LUFS, -23.0 on a phone, -9.9 | 6 ms, loudest at 0.04 s | 0 / 0 / 30 / 70 |
| MeadowBed | falling star, last ending: birds over the meadow before the star falls. From 24.9 s, where they sing most: -31 LUFS in the 3.3 s the film plays | 70.8 s, middle -34 LUFS, -27.6 on a phone, -18.2 | goes round | 12 / 43 / 24 / 21 |
| CloudTrot | coming home on a cloud: it trots in on four woolly feet, thirteen soft pats at the beats its body bounces at in the film, quick and far at first, slower and nearer | 0.9 s, -23.1 LUFS, -24.1 on a phone, -5.4 | 0 ms, loudest at 0.85 s | 0 / 20 / 67 / 12 |
| WetDogShake | the same: the cloud shakes itself like a wet dog, a floppy "fwup" at every turn, 14 a second like its picture, from ear to ear | 0.6 s, -20.9 LUFS, -21.4 on a phone, -7.3 | 8 ms, loudest at 0.26 s | 0 / 16 / 58 / 25 |
| SighOut | coming home at full speed: he breathes out once he stands; the breath of BreathPuff, slower and lower. Played Over, because it falls into the held breath | 0.8 s, -22.0 LUFS, -22.1 on a phone, -10.1 | 15 ms, loudest at 0.06 s | 0 / 1 / 72 / 27 |
| SlideWhistleDown | the Storm: he drops out of the still air; down at 0.33 s (Hit). Played Over, because it falls into the held breath | 0.4 s, -20.5 LUFS, -20.5 on a phone, -11.6 | 0 ms, big moment at 0.33 s | 0 / 0 / 99 / 1 |
| SwellRush | the Eclipse: the edge of the shadow runs over the valley at us; Hit is where it is here | 1.7 s, -21.1 LUFS, -21.5 on a phone, -5.1 | 272 ms, big moment at 1.5 s | 4 / 9 / 87 / 0 |
| BalloonPop | the gift on balloons: one balloon goes at each pull, each a little higher; takes the place of RevealPop | 0.3 s, -20.8 LUFS, -21.9 on a phone, -5.4 | 0 ms, loudest at 0.00 s | 0 / 16 / 75 / 9 |
| PawStep | the gift that runs away on giant paws: every step; takes the place of LandingBoom | 0.5 s, -18.5 LUFS, -29.7 on a phone, -2.9 | 0 ms, loudest at 0.02 s | 44 / 49 / 6 / 0 |
| BoxSlam | the gift on balloons: the empty box comes down over him; takes the place of GateOpen | 0.8 s, -18.0 LUFS, -23.9 on a phone, -0.7 | 0 ms, loudest at 0.01 s | 27 / 50 / 21 / 1 |
| GiantInhale | Boreas draws the air in before he blows; Hit is where he is full | 2.3 s, -19.2 LUFS, -19.6 on a phone, -7.9 | 323 ms, loudest at 2.05 s | 0 / 11 / 81 / 8 |
| GiantBlow | Boreas blows: the gale is on us at once | 3.6 s, -15.6 LUFS, -17.3 on a phone, -6.9 | 0 ms, loudest at 0.08 s | 11 / 20 / 69 / 0 |
| SnowBurst | a heap of snow flies apart, or he drops into one | 0.9 s, -18.4 LUFS, -21.1 on a phone, -1.7 | 0 ms, loudest at 0.01 s | 10 / 46 / 35 / 9 |
| SnowStep | a boot in the event's snow | 0.3 s, -22.9 LUFS, -23.2 on a phone, -7.7 | 0 ms, loudest at 0.01 s | 0 / 13 / 40 / 47 |
| GiantLaugh | Boreas laughs | 2.4 s, -18.0 LUFS, -18.7 on a phone, -5.6 | 0 ms, loudest at 0.52 s | 0 / 3 / 96 / 1 |
| Hiccup | the Olympus Potion's film: his hiccups | 0.3 s, -19.6 LUFS, -19.7 on a phone, -8.1 | 8 ms, loudest at 0.11 s | 0 / 0 / 92 / 8 |
| Gulp | the Olympus Potion's film: he drinks | 0.5 s, -18.9 LUFS, -24.5 on a phone, -4.3 | 0 ms, loudest at 0.00 s | 0 / 59 / 40 / 0 |
| Shutter | after a reveal: the selfie | 0.2 s, -23.2 LUFS, -25.2 on a phone, -1.1 | 0 ms, loudest at 0.06 s | 0 / 50 / 31 / 19 |
| BoyGiggle | after a reveal and in the event: he giggles | 0.8 s, -20.6 LUFS, -20.7 on a phone, -13.1 | 0 ms, loudest at 0.23 s | 0 / 0 / 96 / 4 |
| BiscuitCrunch | after a reveal: the pet eats its treat | 0.8 s, -22.7 LUFS, -22.9 on a phone, -3.5 | 0 ms, loudest at 0.06 s | 0 / 8 / 27 / 65 |
| FlameCatch | the Solar film: the tree catches fire | 1.3 s, -18.6 LUFS, -18.9 on a phone, -3.9 | 20 ms, loudest at 0.16 s | 1 / 6 / 91 / 2 |
| CandleOut | the Eclipse film: the candle is blown out | 0.5 s, -21.4 LUFS, -21.4 on a phone, -3.9 | 0 ms, loudest at 0.01 s | 0 / 0 / 94 / 6 |
| Purr | the Eclipse film: the big eyes were friendly | 1.8 s, -22.0 LUFS, -24.7 on a phone, -2.9 | 27 ms, loudest at 0.82 s | 5 / 43 / 51 / 1 |
| CorkSqueak | the potion film: the cork works itself loose | 0.4 s, -24.2 LUFS, -24.2 on a phone, -13.4 | 1 ms, loudest at 0.30 s | 0 / 0 / 90 / 10 |
| CorkPop | the potion film: the cork flies off | 0.3 s, -21.3 LUFS, -21.4 on a phone, -5.4 | 0 ms, loudest at 0.00 s | 0 / 0 / 94 / 5 |

| Key | Part | Asset id | Creator | Name | Asset length | How it plays |
|---|---|---|---|---|---|---|
| HueSplat | 1 | 80945482981816 | our own (tools/film_synth.py) | FilmHueSplat.wav | 0.3 s | volume 0.65 |
| HairFizz | 1 | 102413072002727 | our own (tools/film_synth.py) | FilmHairFizz.wav | 0.9 s | volume 1.3 |
| MoonBoing | 1 | 124110131283929 | our own (tools/film_synth.py) | FilmMoonBoing.wav | 0.8 s | volume 0.9 |
| CrabSnap | 1 | 87146081251709 | our own (tools/film_synth.py) | FilmCrabSnap.wav | 0.3 s | volume 1.3 |
| TeethChatter | 1 | 113720482138429 | our own (tools/film_synth.py) | FilmTeethChatter.wav | 1.4 s | volume 1.1 |
| StoneSkip | 1 | 77199330622799 | our own (tools/film_synth.py) | FilmStoneSkip.wav | 0.4 s | volume 1 |
| DizzyStars | 1 | 117708727759216 | our own (tools/film_synth.py) | FilmDizzyStars.wav | 1.8 s | volume 0.4 |
| SmallCough | 1 | 73343361921732 | our own (tools/film_synth.py) | FilmSmallCough.wav | 0.3 s | volume 0.9 |
| StarWhistle | 1 | 134066061377999 | our own (tools/film_synth.py) | FilmStarWhistle.wav | 2.2 s | volume 0.33 |
| CeremonyDrum | 1 | 126941153454766 | our own (tools/film_synth.py) | FilmCeremonyDrum.wav | 0.6 s | volume 0.65 |
| IceSkate | 1 | 90278378630299 | our own (tools/film_synth.py) | FilmIceSkate.wav | 2.4 s | volume 0.4 |
| ScanSweep | 1 | 76568601663883 | our own (tools/film_synth.py) | FilmScanSweep.wav | 0.9 s | volume 0.4 |
| FingerFlick | 1 | 84398010678616 | our own (tools/film_synth.py) | FilmFingerFlick.wav | 0.2 s | volume 1.3 |
| WoodCreak | 1 | 131618385684225 | our own (tools/film_synth.py) | FilmWoodCreak.wav | 0.5 s | volume 0.33 |
| LeafGiggle | 1 | 121315034175927 | our own (tools/film_synth.py) | FilmLeafGiggle.wav | 0.7 s | volume 0.8 |
| GiantSneeze | 1 | 77286971264334 | our own (tools/film_synth.py) | FilmGiantSneeze.wav | 2.0 s | volume 1.15 |
| TeethClack | 1 | 89435681533922 | our own (tools/film_synth.py) | FilmTeethClack.wav | 0.4 s | volume 1.5 |
| HeelSkid | 1 | 106240532686765 | our own (tools/film_synth.py) | FilmHeelSkid.wav | 0.6 s | volume 0.6 |
| MetalNod | 1 | 136159471099259 | our own (tools/film_synth.py) | FilmMetalNod.wav | 1.1 s | volume 0.58 |
| GlassTap | 1 | 9119918673 | ProSoundEffects | Tap On Glass Window 1 (SFX) | 3.2 s | volume 2.6, from 2.235 s |
| PillowPat | 1 | 9113384704 | ProSoundEffects | Bed Movement 1 (SFX) | 4.9 s | volume 1.6, from 2.035 s, 0.3 s long, fades out over 0.08 s |
| FeatherPat | 1 | 9113384704 | ProSoundEffects | Bed Movement 1 (SFX) | 4.9 s | volume 1.9, pitch 1.3, from 2.035 s, 0.2 s long |
| LeafPat | 1 | 9120080336 | ProSoundEffects | Tissue Paper Impact 9 (SFX) | 0.7 s | volume 1.8, pitch 1.3, from 0.04 s, 0.32 s long, fades out over 0.2 s |
| BreathPuff | 1 | 9113702955 | ProSoundEffects | Candles Blow Out Airy Breath Exhale 2 (SFX) | 0.6 s | volume 3 |
| Pfff | 1 | 9113702955 | ProSoundEffects | Candles Blow Out Airy Breath Exhale 2 (SFX) | 0.6 s | volume 3.3, pitch 1.35 |
| MeadowBed | 1 | 9113444532 | ProSoundEffects | Birds Peaceful 2 (SFX) | 70.8 s | volume 8, from 24.9 s, fades in over 0.15 s |
| CloudTrot | 1 | 132471390786282 | our own (tools/film_synth.py) | FilmCloudTrot.wav | 0.9 s | volume 0.9 |
| WetDogShake | 1 | 99936295804138 | our own (tools/film_synth.py) | FilmWetDogShake.wav | 0.6 s | volume 0.9 |
| SighOut | 1 | 9113702955 | ProSoundEffects | Candles Blow Out Airy Breath Exhale 2 (SFX) | 0.6 s | volume 3.2, pitch 0.8 |
| SlideWhistleDown | 1 | 75191891383225 | our own (tools/film_synth.py) | FilmSlideWhistleDown.wav | 0.4 s | volume 0.37 |
| SwellRush | 1 | 108061024380708 | our own (tools/film_synth.py) | FilmSwellRush.wav | 1.7 s | volume 0.9 |
| BalloonPop | 1 | 83465973990825 | our own (tools/film_synth.py) | FilmBalloonPop.wav | 0.3 s | volume 0.8 |
| PawStep | 1 | 76668779546179 | our own (tools/film_synth.py) | FilmPawStep.wav | 0.5 s | volume 1 |
| BoxSlam | 1 | 132452955091143 | our own (tools/film_synth.py) | FilmBoxSlam.wav | 0.8 s | volume 1.3 |
| GiantInhale | 1 | 123393412225548 | our own (tools/film_synth.py) | FilmGiantInhale.wav | 2.3 s | volume 0.75 |
| GiantBlow | 1 | 71955637473127 | our own (tools/film_synth.py) | FilmGiantBlow.wav | 3.6 s | volume 0.72 |
| SnowBurst | 1 | 136813971427530 | our own (tools/film_synth.py) | FilmSnowBurst.wav | 0.9 s | volume 1.15 |
| SnowStep | 1 | 93537390790441 | our own (tools/film_synth.py) | FilmSnowStep.wav | 0.3 s | volume 0.6 |
| GiantLaugh | 1 | 139970464747320 | our own (tools/film_synth.py) | FilmGiantLaugh.wav | 2.4 s | volume 0.75 |
| Hiccup | 1 | 121584428782019 | our own (tools/film_synth.py) | FilmHiccup.wav | 0.3 s | volume 0.55 |
| Gulp | 1 | 136606399773849 | our own (tools/film_synth.py) | FilmGulp.wav | 0.5 s | volume 0.85 |
| Shutter | 1 | 132567618896230 | our own (tools/film_synth.py) | FilmShutter.wav | 0.2 s | volume 1.4 |
| BoyGiggle | 1 | 86352752113153 | our own (tools/film_synth.py) | FilmBoyGiggle.wav | 0.8 s | volume 0.31 |
| BiscuitCrunch | 1 | 71664416793521 | our own (tools/film_synth.py) | FilmBiscuitCrunch.wav | 0.8 s | volume 1.1 |
| FlameCatch | 1 | 87255978517908 | our own (tools/film_synth.py) | FilmFlameCatch.wav | 1.3 s | volume 0.9 |
| CandleOut | 1 | 81605609764796 | our own (tools/film_synth.py) | FilmCandleOut.wav | 0.5 s | volume 0.9 |
| Purr | 1 | 122512866774817 | our own (tools/film_synth.py) | FilmPurr.wav | 1.8 s | volume 1 |
| CorkSqueak | 1 | 115471814968217 | our own (tools/film_synth.py) | FilmCorkSqueak.wav | 0.4 s | volume 0.3 |
| CorkPop | 1 | 106986702609502 | our own (tools/film_synth.py) | FilmCorkPop.wav | 0.3 s | volume 0.75 |

Checked: film_synth.py's own tests pass for each of ours; mixed offline with what plays beside it in its film, every key but the bed rises 10 dB or more over the rest in its best band (HairFizz, SighOut and TeethClack the least); `film_mix.py holes` finds no hole and `cuts` none of these keys cut off; `check_sound_lengths.py` in Studio: all 223 sounds load, none is longer than its MaxSeconds. Not checked: nobody has listened, and the films have not been played with their new sounds.

Weaker than the rest: whatever has a voice in it (GiantSneeze, SmallCough, LeafGiggle) is synthesised and may sound a little like it; CeremonyDrum keeps little on a phone (-32 LUFS); MeadowBed's birds were recorded very quietly and are lifted a lot, their own hiss with them.

## The creatures' voices (2026-12-27)

For the signature moves (`src/client/Pets/Moves`). Chosen by measuring: where the voice begins, how long it lasts, and that a phone can play it (not nearly all of it under 250 Hz). Not listened to.

| Key | Layer | Asset id | Creator | Name | Length | Set |
|---|---|---|---|---|---|---|
| VoiceHowl | 1 | 9120790124 | ProSoundEffects | Wolf Howl Human- Like 5 (SFX) | 2.2 s | volume 0.44, from 0.2 s |
| VoiceElephant | 1 | 9114300941 | ProSoundEffects | Elephant Trumpets Grunts 1 (SFX) | 2.8 s | volume 1.2, from 0.74 s |
| VoiceLion | 1 | 9116302323 | ProSoundEffects | Lion Roar Short Blast Attack Angry Sharp 2 (SFX) | 1.5 s | volume 1 |
| VoiceTiger | 1 | 9120039885 | ProSoundEffects | Tiger Growls 8 (SFX) | 1.3 s | volume 6.5, from 0.1 s |
| VoiceBear | 1 | 9117733732 | ProSoundEffects | Polar Bear 1 (SFX) | 2.1 s | volume 0.72, from 0.26 s |
| VoiceDragon | 1 | 9113985604 | ProSoundEffects | Creature Roar Mix Of Animals Gate Creaks 1 (SFX) | 3.3 s | volume 1.4, from 0.03 s, for 2.2 s |
| VoiceGrowl | 1 | 9116291139 | ProSoundEffects | Lion Growls 10 (SFX) | 1.9 s | volume 1.65, from 0.3 s |
| VoiceBull | 1 | 9113636724 | ProSoundEffects | Bull Vocals 2 (SFX) | 1.0 s | volume 6.2 |
| VoiceSeal | 1 | 9118876144 | ProSoundEffects | Seal Bark Human Like Bark Heaving Rhythmic 3 (SFX) | 2.5 s | volume 2.3, from 0.58 s, for 1.2 s |
| VoiceRam | 1 | 9119065845 | ProSoundEffects | Sheep Blats 6 (SFX) | 3.1 s | volume 0.64, from 1.5 s |
| VoiceScreech | 1 | 9125474870 | ProSoundEffects | Creature Screech Pterodactyl Vocals Screams  (SFX) | 1.8 s | volume 1.2, from 0.04 s |
| VoiceHiss | 1 | 9125475729 | ProSoundEffects | Creature Vocal Spider Growl Belch Hiss Snarl (SFX) | 1.6 s | volume 3.4 |
| VoiceCroak | 1 | 9114688047 | ProSoundEffects | Gulping Water Glottal Croaks Slurp Water 1 (SFX) | 1.2 s | volume 6.9, from 0.45 s |
| VoiceMonkey | 1 | 9113718194 | ProSoundEffects | Capucine Monkey 23 (SFX) | 2.0 s | volume 3.9, from 0.62 s |

## The game's own effects nearer to other games (28 December 2026)

The owner: "check our game audio compared to other games. whys ours so different". Measured against 9 videos of 6 games: their short effects lead, ours sat under the music. Old against new to hear: `qa/rp/sound/index.html`; the old ids stand in the comments of `src/shared/AudioConfig.luau`.

| Key | Asset id | Creator | Name | Listed s |
|---|---|---|---|---|
| UIClick, ClaimGift, RevealLegendary | 9112751731 | ProSoundEffects | Bubble Bloop High Pitched Cute 6 (SFX) | 0.5 |
| CoinGain, Purchase, ClaimGift, EggPick | 9117042092 | ProSoundEffects | Music Box Swan Lake Single Notes 3 (SFX) | 2.4 |
| Purchase | 9113728625 | ProSoundEffects | Cash Register 1 (SFX) | 1.1 |
| TrainNote | 9120917813 | ProSoundEffects | Wood Impacts Soft Impacts On Temple Blocks 6 (SFX) | 0.5 |
| TimingPerfect | 9125648137 | ProSoundEffects | Magic Zoom Up Sharp Tubular Whoosh Fast Hiss (SFX) | 0.8 |
| TimingPerfect | 1846545157 | APMOfficial | Flute Gliss Up | 2.4 |
| WingFlap | 9119705410 | ProSoundEffects | Swish Paddle Swish Various Versions Short 3 (SFX) | 0.4 |
| EggPick | 9112752910 | ProSoundEffects | Bubble Wobble Comic Bloops Slight Rhythm 4 (SFX) | 0.7 |
| RevealLegendary | 9045119921 | APMOfficial | Mascot Party - Mnemonic1 | 3.9 |
| MusicHub | 108473305806813 | DistrokidOfficial | Suncatcher in the Window | 72.8 |

## The tunes since 1 January 2027

Seven keys, six recordings, all of them from the lists above: every other Music and Cue row there is history. Why these, and what was measured: docs/SOUND_MIX.md.

| Key | Asset id | Creator | Name | Was |
|---|---|---|---|---|
| MusicHub | 108473305806813 | DistrokidOfficial | Suncatcher in the Window | MusicHub |
| MusicSky | 1837824805 | APMOfficial | Adventure of the Skies (A) | MusicFlight |
| MusicStars | 1842186397 | APMOfficial | Magical Tale | MusicStars2, CueMagic |
| MusicSpace | 9042798478 | APMOfficial | Defender Of Men | MusicMyth1 |
| MusicMyth | 9042798921 | APMOfficial | Keys To Freedom | MusicDawn1 |
| MusicReveal, MusicRise | 1840017377 | APMOfficial | The Secret Miracle | CueStars |
