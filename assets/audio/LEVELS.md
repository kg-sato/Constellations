# How loud every sound is

Written by `python tools/film_mix.py levels` from `src/shared/AudioConfig.luau`, the samples Roblox gives of each file and the calls in `src`: change it there, not here.
Loudness is the loudest 400 ms as the player hears it, in LUFS (closer to 0 = louder), every slider at its default: the file times its volume, its Gain and its SoundGroup, for music after the leveller.
A call can ask for less or more than the key's own volume. The music's middle is about -29 LUFS; the ladder (AudioConfig.Kinds) stands on that.

## A big hit, a pet's voice, a prize: at most -24.5 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| GlassCrash | SetsGlass, S08, S13 | he flies through the window: safety glass, a smash, a long fall of splinters | -25.6 |  | 3.8 s | 6 |
| HitSub | FrostIntro, GiftWays, HomeWays and 23 more | the low floor under every big hit | -25.6 |  | 2.6 s | 6 |
| HitBraam | HorizonFilm, SetsDawn, SetsRavens and 9 more | the horn of doom, a reveal | -25.7 |  | 5.0 s | 6 |
| HitCrater | FusionWays, GiftWays, HomecomingFilm and 29 more | a body or a gift the size of a house hitting the ground | -25.8 |  | 4.9 s | 6 |
| TimeResume | SetsArcade, SetsGlass, TakeoffFilm and 4 more | time slamming forward again | -26.0 |  | 4.3 s | 6 |
| HitThunder1 | FusionWays, HorizonFilm, MomentsFilm and 11 more | near thunder, the strike itself | -26.0 |  | 6.0 s | 6 |
| BoltStrike | EventStorm, EventWays, SetsThunder and 5 more | a bolt beside him | -26.0 |  | 1.6 s | 6 |
| HitMagic | FrostIntro, FusionWays, GiftWays and 40 more | a burst of light | -26.3 |  | 4.5 s | 6 |
| SonicBoom | SetsJets | he breaks the sound barrier: the recorded sonic booms hold nothing a phone can play, so a tonal blast and a rocket rush lie over it | -26.5 |  | 3.8 s | 6 |
| HitBoom | Film, FrostIntro, FusionWays and 30 more | the everyday big hit | -26.8 |  | 5.7 s | 6 |
| RevealLegendary | GiftWays, SetsGift, CutsceneClient and 3 more | a legendary pet | -27.0 |  | 4.9 s | 6 |
| RevealSecret | GiftWays, SetsGift, CutsceneClient and 2 more | a secret pet | -27.1 |  | 7.7 s | 6 |
| EventStart | EventSky, RevealBeats | a sky event is there | -27.1 |  | 2.6 s | 6 |
| ChoirHit | EggFilm, FusionWays, GiftWays and 26 more | the choir's shout on a payoff | -27.2 |  | 5.5 s | 6 |
| HitGlass | HorizonFilm, SetsArcade, SetsGlass and 11 more | the sky cracking like glass | -27.5 |  | 3.6 s | 6 |
| IceBurst | EggFilm, SetsPhoenix, S08 and 2 more | the egg bursts: a block of ice shatters, a big crack, cubes rain down | -27.6 |  | 3.5 s | 6 |
| Fanfare | FusionWays, GiftWays, HomecomingFilm and 16 more | new wings, a finished page, a jackpot | -27.9 |  | 2.6 s | 6 |
| HitThunder2 | FusionWays, SetsFusion, SetsThunder and 5 more | a second strike that does not sound like the first | -28.3 |  | 5.0 s | 6 |
| HitMetal | EventStorm, SetsArcade, SetsForge and 11 more | the colossal hand's hammer | -28.5 |  | 6.9 s | 6 |
| RevealMythic | GiftWays, SetsGift, CutsceneClient and 1 more | a mythic pet | -28.6 |  | 4.8 s | 6 |
| PetYelp | FusionWays, GiftWays, FallFilm and 4 more | a pet startled or carried off | -29.4 |  | 0.8 s | 6 |
| GateShatter | CorridorVFXClient, CutsceneClient, RevealBeats | through a section's gate | -29.5 |  | 1.2 s | 6 |
| ChoirSwell | EventWays, OpeningFilm, PotionFilm and 27 more | a choir swelling as something holy opens | -29.6 |  | 7.4 s | 6 |
| LaunchThump | EventFilm, OpeningFilm, TakeoffFilm and 8 more | the launch, a jackpot | -30.3 |  | 1.6 s | 6 |
| SpiritCall | FusionWays, SetsCallBack, SetsFusion and 7 more | the giant spirit in the Secret world calling | -31.1 |  | 6.1 s | 6 |
| MonsterBreath | Epic, Mythic | its breathing in the dark | -31.3 |  | 6.5 s | 6 |
| Whack | FallEndingsStar, FallOpenings, S01 and 4 more | a body blow, on top of HitBoom | -31.7 |  | 0.7 s | 6 |
| PetJoy | EventWays, FusionWays, GiftWays and 28 more | the pet's happy greeting after a rescue | -32.8 |  | 1.9 s | 6 |
| CrowdPets | EventWays, GiftWays, HomecomingFilm and 4 more | the pets in the pen running to meet the new one | -33.1 |  | 3.0 s | 6 |
| LandingBoom | EventFilm, FusionWays, HomecomingFilm and 18 more | a landing | -33.3 |  | 1.1 s | 6 |
| TimingPerfect | AudioController, CutsceneClient, QteUI | a perfect launch | -36.9 |  | 1.1 s | 6 |

## Any other effect: at most -26.5 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| ClampLock | SetsJets, S01, S04 and 4 more | a wing part locks: heavy metal, a latch, one bang | -26.9 |  | 1.2 s | 6 |
| Afterburner | SetsJets | the burners light: a burst of fire, a thruster, a deep rush that lasts | -27.0 |  | 4.0 s | 6 |
| GiantBlow | EventArrival, S14 | Boreas blows: the gale is on us at once | -27.1 |  | 3.6 s | 6 |
| FireBowl | SetsDawn, SetsOlympus, Primordial | a bowl of fire lights: a burst, a whoosh, flames for three seconds | -27.3 |  | 3.6 s | 6 |
| ArcadeWin | SetsArcade | the level is won | -27.5 |  | 1.9 s | 6 |
| PhoenixCry | SetsPhoenix, S01, S03 and 4 more | the grown phoenix calls: a large bird with a long echo, a hawk's edge over it | -27.6 |  | 4.0 s | 6 |
| TimeStop | SetsArcade, SetsGlass, SetsPhoenix and 12 more | time grinding to a halt | -27.7 |  | 2.7 s | 6 |
| GiantSneeze | FrostIntro | falling star, second opening: "hah... haaah...", a held moment, "TCHOO" | -28.0 |  | 2.0 s | 6 |
| GlassGather | SetsGlass | the panes fly back together | -28.0 |  | 3.6 s | 6 |
| TrumpetCall | FrostIntro, SetsDawn, SetsOlympus and 1 more | the trumpets of the gate, at pitch 1, 1.26 and 1.5 a chord | -28.0 |  | 2.6 s | 6 |
| IceCrack | EggFilm, SetsDawn, SetsPhoenix and 3 more | the egg cracks: a short dry crackle with a snap in front | -28.5 |  | 0.9 s | 6 |
| RavenFlock | SetsRavens | the flock round him: a burst of many wings, four calls, small wings close by | -28.5 |  | 4.2 s | 6 |
| MarbleCrack | SetsOlympus | marble cracks: a boulder splits, rock under it, chips of china | -28.6 |  | 2.4 s | 6 |
| WaterSplash | SetsLagoon, SetsRainbow, S02 and 7 more | a toe or a wing strikes the water: a big splash and the hiss of its fan | -28.7 |  | 2.4 s | 6 |
| ZapDash | SetsDawn, SetsThunder, WorkshopFilm and 4 more | a dash too fast to see: electric whoosh with a zap in front | -28.8 |  | 1.2 s | 6 |
| VoiceElephant | S13, S17 |  | -28.8 |  | 2.0 s | 6 |
| VoiceGrowl | S06, S09, S10 and 3 more |  | -28.8 |  | 1.4 s | 6 |
| VoiceDragon | S03, S06, S07 and 1 more |  | -28.9 |  | 2.2 s | 6 |
| VoiceRam | S12 |  | -28.9 |  | 1.6 s | 6 |
| VoiceTiger | S13, S17 |  | -28.9 |  | 1.2 s | 6 |
| ArcadePower | SetsArcade | a part of the wings picked up | -29.0 |  | 0.8 s | 6 |
| RiserReverse | GiftWays, SetsGift, SetsGlass and 10 more | everything sucked back into one point, 2 s | -29.0 |  | 2.5 s | 6 |
| VoiceHiss | S09 |  | -29.0 |  | 1.4 s | 6 |
| VoiceHowl | S01, S03, S04 and 3 more |  | -29.0 |  | 2.0 s | 6 |
| VoiceBull | S07, S09, S12 |  | -29.0 |  | 0.7 s | 6 |
| VoiceSeal | S08 |  | -29.0 |  | 1.2 s | 6 |
| CrystalPing | EventFrost, FrostIntro, SetsDawn and 5 more | the crystals answer, up a scale | -29.0 |  | 3.2 s | 6 |
| VoiceCroak | S02 |  | -29.0 |  | 0.7 s | 6 |
| BellToll | HorizonFilm, MomentsFilm, SetsCallBack and 14 more | a cathedral bell, one stroke | -29.0 |  | 7.0 s | 6 |
| TurbineSpool | SetsDawn, SetsJets, S03 | the turbines run up: the whine climbs for 3.2 s (Hit), a deep turbine under it | -29.0 |  | 4.0 s | 6 |
| VoiceBear | S07, S08, S12 |  | -29.0 |  | 1.4 s | 6 |
| VoiceMonkey | S14 |  | -29.0 |  | 1.4 s | 6 |
| HarpNote | EventEclipse, SetsDawn, SetsGrove and 4 more | one note a bead of colour, up the scale | -29.0 |  | 2.8 s | 6 |
| VoiceLion | S06 |  | -29.1 |  | 1.3 s | 6 |
| VoiceScreech | S04 |  | -29.2 |  | 1.3 s | 6 |
| EyeOpen | SetsRavens, S05, S11 | two eyes light up in the dark: a slowed piano string and a ringing flash | -29.5 |  | 3.0 s | 6 |
| BoxSlam | FrostIntro, GiftWays, PenStations | the gift on balloons: the empty box comes down over him | -29.5 |  | 0.8 s | 6 |
| StarPing | PotionFilm, SetsDawn, SetsStars and 1 more | one star touched | -29.5 |  | 2.4 s | 6 |
| CrystalGrow | SetsMoon, S08 | crystals grow out of the ground: ice that freezes and crackles, glass tinkling low | -29.6 |  | 5.0 s | 6 |
| RiserShort | FusionWays, OpeningFilm, SetsForge and 17 more | the 1.5 s climb into a hit | -29.6 |  | 1.6 s | 6 |
| SnowBurst | EggFilm, EventFrost, FrostIntro and 3 more | a heap of snow flies apart, or he drops into one | -29.9 |  | 0.9 s | 6 |
| PawStep | GiftWays, SetsCallBack, AllOfThem and 3 more | the gift that runs away on giant paws: every step | -30.0 |  | 0.5 s | 6 |
| MushroomDrum | SetsGrove, S14 | the mushrooms as drums: our own ceremony drum tuned to A in two octaves and, soft, our own star note on the same A for phones. No jitter: it plays a tune | -30.1 |  | 0.7 s | 6 |
| RiserLong | SetsFusion, SetsStars, TakeoffFilm and 5 more | the 4 s climb into a payoff | -30.1 |  | 4.1 s | 6 |
| CrystalRing | FrostIntro, FusionWays, SetsArcade and 27 more | one clear glass note | -30.1 |  | 3.4 s | 6 |
| FlameCatch | EventWays, S06, S07 and 3 more | the Solar film: the tree catches fire | -30.1 |  | 1.3 s | 6 |
| StoneRise | FusionWays, GiftWays, SetsForge and 15 more | a stone hand or a stair rising out of the ground | -30.2 |  | 7.1 s | 6 |
| PowerUp | S11, RevealBeats | a pet's power | -30.3 |  | 1.9 s | 6 |
| BubbleRise | SetsLagoon, S05, S06 and 3 more | bubbles that rise, small ones and a big gurgle | -30.3 |  | 1.9 s | 6 |
| MoonBoing | FusionWays, GiftWays, PotionFilm | land 5: the moon's ground springs him up: a deep rubber string, "boi-oi-oing" | -30.4 |  | 0.8 s | 6 |
| Gulp | PotionFilm, S06 | the Olympus Potion's film: he drinks | -30.4 |  | 0.5 s | 6 |
| StarLine | SetsStars | the golden line he draws from star to star: four sparkling passes that follow one another without a gap, 9 s | -30.4 |  | 9.0 s | 6 |
| SwordTouch | SetsOlympus, S01, S08 and 7 more | the flat of a sword on his shoulder: one touch of steel that rings on | -30.5 |  | 2.3 s | 6 |
| HairFizz | EventWays | land 3: his hair stands on end after the lightning: small crackles that thin out | -30.5 |  | 0.9 s | 6 |
| SurfRide | SetsRainbow | he surfs the rainbow, up to 7.3 s: water spray, the wash at a sailing boat's bow and a sliding board under it | -30.5 |  | 7.3 s | 6 |
| ArcadeCoin | SetsArcade, SetsDawn | a coin, up a scale | -30.5 |  | 0.5 s | 6 |
| PhoenixChirp | SetsPhoenix, S01 | the chick: our own voice, "chee-ip" | -30.5 |  | 1.1 s | 6 |
| RavenCaw | SetsDawn, SetsRavens, S07 and 1 more | one raven, close | -30.6 |  | 0.9 s | 6 |
| CountBeep | SetsJets | the starting lights | -30.6 |  | 0.5 s | 6 |
| StoneTurn | SetsOlympus, S03, S05 and 5 more | heads of stone turn: rock that moves and a heavy scrape under it | -30.6 |  | 3.0 s | 6 |
| IceBreath | SetsPhoenix, EventArrival | the chick sneezes frost, his breath in the cold: a breath with a voice in it and a spray | -30.6 |  | 1.9 s | 6 |
| GiantInhale | SetsCallBack, EventArrival, S12 | Boreas draws the air in before he blows | -30.7 |  | 2.3 s | 6 |
| TeethClack | S03, S06, S07 and 3 more | falling star, the hunt: the monster's jaws shut | -30.8 |  | 0.4 s | 6 |
| FishCall | SetsLagoon, S08, S11 and 1 more | the old fish speaks: a contrabass clarinet that plays a whale, a low flutter under it | -30.9 |  | 2.8 s | 6 |
| RobotArm | SetsJets, S04 | an arm of the workshop travels and stops with a click after 0.55 s (Hit), so that Land puts the stop on the lock | -30.9 |  | 0.8 s | 6 |
| SparkleRise | EggFilm, EventEclipse, FusionWays and 45 more | light and stars climbing | -31.0 |  | 4.3 s | 6 |
| Hiccup | PotionFilm | the Olympus Potion's film: his hiccups | -31.1 |  | 0.3 s | 6 |
| HarpGliss | EventEclipse, OpeningFilm, SetsDawn and 24 more | a harp swept from low to high | -31.4 |  | 3.2 s | 6 |
| BoltHold | SetsThunder, RevealWayRope | he holds the bolt in his fist: a Tesla coil and an arc under it, without a gap for 4 s | -31.4 |  | 4.0 s | 6 |
| MoltenPour | SetsForge, TierMoments | molten metal running into the mould | -31.4 |  | 4.5 s | 6 |
| LineRun | SetsLagoon | the line runs out: a fishing reel | -31.4 |  | 1.7 s | 6 |
| ArcadeJump | SetsArcade | he hops, as in an old game | -31.4 |  | 0.2 s | 6 |
| StarWhistle | FallEndingsStar, S12, S15 | the same: a star falls out of the sky | -31.4 |  | 2.2 s | 6 |
| MetalNod | SetsHall, S03 | the hall film: the golden giant nods, a groan down and a higher one up, 0.4 s each like his head | -31.5 |  | 1.1 s | 6 |
| HeelSkid | EventFrost, EventStorm, EventWays and 4 more | the workshop's speed film: he brakes on his heels in the grass | -31.7 |  | 0.6 s | 6 |
| LightChirp | SetsGrove, S04, S14 | the small lights answer: our own chick call, higher and softer, with a tiny bell | -31.7 |  | 0.8 s | 6 |
| ChainRattle | SetsArcade, SetsForge, S05 and 3 more | the forge's great chains | -31.8 |  | 3.9 s | 6 |
| StoneSkip | FallEndings | falling star, second ending: he skips over the grass like a flat stone | -31.8 |  | 0.4 s | 6 |
| CeremonyDrum | SetsOlympus, S14 | the Olympus film: every second one of his steps | -31.9 |  | 0.6 s | 6 |
| RopePull | SetsDawn | he pulls the rope of the sun: a rope that stretches, a creak on it | -32.0 |  | 1.9 s | 6 |
| SlideWhistleDown | EventStorm, FusionWays, WorkshopFilm | the Storm: he drops out of the still air | -32.0 |  | 0.4 s | 6 |
| BoyGiggle | EventFrost, FrostIntro, PotionFilm and 2 more | after a reveal and in the event: he giggles | -32.1 |  | 0.8 s | 6 |
| CogTurn | SetsTomb, S13 | the floor turns on its great cog: a ship's wheel ratchet, a large gear, one deep clunk | -32.1 |  | 2.2 s | 6 |
| BalloonPop | GiftWays | the gift on balloons: one balloon goes at each pull, each a little higher | -32.3 |  | 0.3 s | 6 |
| SmallCough | FallEndingsStar | falling star, last ending: he coughs up soot, twice | -32.3 |  | 0.3 s | 6 |
| WetDogShake | EventFrost, HomeWays, S14 | the same: the cloud shakes itself like a wet dog, a floppy "fwup" at every turn, 14 a second like its picture, from ear to ear | -32.4 |  | 0.6 s | 6 |
| RodCreak | SetsLagoon | the rod bends: a bow that is drawn, a rope that creaks | -32.5 |  | 2.3 s | 6 |
| SwellRush | EventEclipse, FrostIntro, S05 and 8 more | the Eclipse: the edge of the shadow runs over the valley at us | -32.6 |  | 1.7 s | 6 |
| FingerFlick | FrostIntro, GiftWays | land 11: the giant finger flicks him off | -32.8 |  | 0.2 s | 6 |
| CorkPop | PotionFilm | the potion film: the cork flies off | -32.8 |  | 0.3 s | 6 |
| CandleOut | EventWays, RevealBeats, Primordial | the Eclipse film: the candle is blown out | -32.9 |  | 0.5 s | 6 |
| SandPour | SetsDawn, SetsTomb, S13 | sand runs into the hall: a slide down a dune, falling grains over it | -33.1 |  | 2.4 s | 6 |
| IceSkate | EventFrost, FrostIntro | land 8: three strokes of a blade, then one long glide that runs out by itself | -33.2 |  | 2.4 s | 6 |
| MoonStep | PotionFilm, SetsMoon, WorkshopFilm | he lands in moon dust: a dull stomp in deep snow and a trickle of grains | -33.3 |  | 1.1 s | 6 |
| SighOut | EventFrost, HomeWays, WorkshopFilm and 2 more | coming home at full speed: he breathes out once he stands | -33.5 |  | 0.8 s | 6 |
| Purr | EventWays | the Eclipse film: the big eyes were friendly | -33.5 |  | 1.8 s | 6 |
| DizzyStars | GiftWays, FallEndings | the same: stars go round his head, a music box from ear to ear, D major | -33.6 |  | 1.8 s | 6 |
| RibbonUnwrap | GiftWays, SetsGift | the giant gift's ribbon pulled off | -33.9 |  | 2.7 s | 6 |
| Heartbeat | EventWays, FusionWays, MomentsFilm and 19 more | tired in flight, held breaths | -34.3 |  | 0.7 s | 6 |
| Charge | FusionWays, SetsRavens, S03 and 11 more | the wing cocoon | -34.3 |  | 1.6 s | 6 |
| BreathPuff | EventFrost, PotionFilm, SetsCallBack and 7 more | the fire wings' tree film: he blows on the ember | -34.4 |  | 0.6 s | 6 |
| SnowStep | EventFrost, S17 | a boot in the event's snow | -34.4 |  | 0.3 s | 6 |
| Pfff | EventFrost, FrostIntro, S01 | the pet tree, third film: he blows a leaf away | -34.5 |  | 0.5 s | 6 |
| GlassStep | SetsGlass, Ascended | he steps on a pane: one small clink with a little body | -34.5 |  | 0.7 s | 6 |
| HueSplat | EventFrost, EventWays | land 2: a stain of colour hits the lens, twice: a wet smack, a soft plop, three small bubbles | -34.6 |  | 0.3 s | 6 |
| CloudTrot | HomeWays | coming home on a cloud: it trots in on four woolly feet, thirteen soft pats at the beats its body bounces at in the film, quick and far at first, slower and nearer | -34.6 |  | 0.9 s | 6 |
| StaminaSputter | CorridorVFXClient, FlightClient | the wings tire | -34.9 |  | 2.0 s | 6 |
| WoodCreak | FrostIntro, FusionWays, GiftWays | the pet tree, second film: a bough bends | -35.4 |  | 0.5 s | 6 |
| GlassTap | EggFilm, FrostIntro, PotionFilm and 1 more | the workshop's speed film: he knocks on the lens. One tap | -35.4 |  | 1.0 s | 6 |
| PillowPat | FrostIntro, GiftWays | falling star, second opening: he pats the giant's nose like a pillow | -35.4 |  | 0.3 s | 6 |
| TeethChatter | GiftWays, S03 | the ice wings' tree film: his teeth chatter, three shivers of small dry clicks | -35.6 |  | 1.4 s | 6 |
| CorkSqueak | PotionFilm | the potion film: the cork works itself loose | -35.7 |  | 0.4 s | 6 |
| FeatherPat | Ascended | land 7: he pats out his burning feather | -35.9 |  | 0.2 s | 6 |
| EggCrack | EggFilm, CutsceneClient | an egg cracks | -36.3 |  | 0.9 s | 6 |
| LaunchWhoosh | OpeningFilm, SetsForge, SetsJets and 11 more | the launch, a gust, a warp | -36.3 |  | 1.1 s | 6 |
| ArcadeCount | SetsArcade | one tick of the counter | -36.6 |  | 0.1 s | 6 |
| CloudHit | OpeningFilm, SetsGift, CorridorVFXClient and 9 more | into a storm cloud; block clouds close | -36.8 |  | 1.0 s | 6 |
| BodyThud | EggFilm, EventEclipse, EventFrost and 56 more | a body or a card lands | -37.7 |  | 0.8 s | 6 |
| ForgeWhoomph | EventWays, S04, S07 and 5 more | with every WorkshopForge | -38.9 |  | 2.8 s | 6 |
| WakeChime | PetMenuLife, PetPenLife, RevealBeats | he wakes up | -41.3 |  | 2.5 s | 6 |
| WingGrow | WorkshopFilm, WindTunnel | a Workshop upgrade: bigger wings | -41.5 |  | 1.7 s | 6 |
| LandingChime | EventEclipse, SetsLagoon, CutsceneClient and 4 more | with every LandingBoom; back in the hub | -41.9 |  | 2.5 s | 6 |
| BreathIn | EventFrost, EventWays, MomentsFilm and 24 more | tired in flight, before a jump | -42.2 |  | 0.8 s | 6 |
| GlideShimmer | EventEclipse, EventStorm, EventWays and 15 more | a Workshop upgrade: glide; the glide-out begins | -43.0 |  | 2.2 s | 6 |
| CloudCrackle | EventWays, OpeningFilm, SetsGlass and 11 more | lightning in a storm cloud | -43.5 |  | 0.6 s | 6 |
| TimingMiss | FlightClient | a missed launch | -44.4 |  | 0.4 s | 6 |
| TimingGood | CutsceneClient, TrainingClient | a good launch; a step up in the training | -47.0 |  | 1.0 s | 6 |

## Comes many times a second: at most -28.5 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| CloudShatter | SetsCallBack, SetsForge, TakeoffFilm and 5 more | a cloud bursts harmlessly | -29.7 |  | 1.0 s | 4 |
| RevealPop | HomeWays, Scenes, SetsGift and 17 more | a thing pops up | -34.7 |  | 0.7 s | 4 |
| PetGreet | EventWays, FusionWays, GiftWays and 10 more | a pet says hello | -35.1 |  | 1.1 s | 4 |
| RingChime | SetsBundle, SetsForge, SetsGlass and 15 more | a ring, a Mega Gust | -38.9 |  | 1.4 s | 5 |
| PickupChime | SetsLagoon, WindTunnel, FlightClient and 7 more | a star or coin caught, a prize landing | -39.0 |  | 1.1 s | 4 |
| WingJet | SetsArcade | every beat of jet wings | -41.0 |  | 0.8 s | 4 |
| WingFlapBig | EventFilm, FusionWays, GiftWays and 34 more | every beat of big wings | -41.8 |  | 0.3 s | 4 |
| RingBody | OpeningFilm, S08, S12 | with every RingChime | -43.8 |  | 0.5 s | 3 |
| TimingTick | HomeWays, SetsGift, CutsceneClient and 11 more | ticks: the launch bar, count-ups, sections in a warp | -44.6 |  | 0.2 s | 3 |
| WingFlap | EventWays, GiftWays, SetsArcade and 10 more | every wing beat | -45.5 |  | 0.3 s | 4 |
| WingCrystal | SetsGlass, SetsMoon, SetsStars and 1 more | every beat of crystal wings | -46.1 |  | 1.1 s | 4 |
| PickupBody | GroundReveal | with every PickupChime | -48.5 |  | 0.5 s | 3 |
| WingLeather | WingMotion |  | -50.4 |  | 0.7 s | 4 |
| WingSoft | WingMotion |  | -50.5 |  | 0.3 s | 4 |
| WingPaper | WingMotion |  | -50.6 |  | 0.6 s | 4 |
| WingGlass | WingMotion |  | -50.6 |  | 0.9 s | 4 |
| FxMythicPlumage | WingMotion | Workshop effect | -50.9 |  | 1.2 s | 6 |
| FxHaloWake | WingMotion | Workshop effect | -51.4 |  | 2.1 s | 6 |
| WingMetal | WingMotion |  | -51.4 |  | 1.1 s | 4 |
| FxFlapBurst | WindTunnel | Workshop effect | -52.3 |  | 0.5 s | 3 |
| FxWingAura | WingMotion | Workshop effect | -52.8 |  | 2.7 s | 6 |
| FxFeatherTrail | WingMotion | Workshop effect | -53.5 |  | 1.7 s | 6 |

## The wind of a movement: at most -31 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| GiftFall | GiftWays, SetsBundle, SetsGift | a gift falling like a meteor | -32.5 |  | 3.4 s | 6 |
| FireWings | OpeningFilm, SetsDawn, SetsPhoenix and 8 more | two wings of fire opening | -33.7 |  | 3.8 s | 6 |
| WhooshBig | EventFilm, EventStorm, EventWays and 47 more | a whole wing or the camera sweeping past | -34.0 |  | 3.9 s | 6 |
| ShadowStep | SetsRavens, S10 | he is gone and somewhere else: a breath of air and a soft low boom | -34.3 |  | 1.6 s | 6 |
| LeafRush | SetsDawn, SetsGrove, S13 and 1 more | he brushes through leaves: palm fronds that swish by and a crunchy rustle | -34.5 |  | 1.9 s | 6 |
| WingUnfurl | EventFilm, EventFrost, EventWays and 36 more | a pair of wings opening | -34.6 |  | 2.1 s | 6 |
| WhooshBy | EventFilm, EventStorm, FrostIntro and 32 more | something crossing from one side to the other | -35.3 |  | 2.0 s | 6 |
| WhooshLow | EventEclipse, EventWays, FusionWays and 37 more | weight moving, more felt than heard | -35.4 |  | 3.5 s | 6 |
| WhooshFast | EventFrost, EventStorm, EventWays and 42 more | a fast move past the lens | -35.6 |  | 1.8 s | 6 |
| WingSlam | SetsForge, SetsStars, SetsThunder and 6 more | one enormous wing beat | -35.9 |  | 1.2 s | 6 |
| StormGust | EventStorm, FrostIntro, MomentsFilm and 12 more | a gust: the long way into the training | -36.0 |  | 2.0 s | 6 |
| DiveWhoosh | EventFilm, HomeWays, OpeningFilm and 9 more | a tumble, the end of a warp | -38.2 |  | 1.7 s | 6 |
| WhipPan | FallEndingsStar, S01, S07 and 1 more | the camera whipping round, under half a second | -39.0 |  | 0.4 s | 6 |
| RockDebris | EventStorm, EventWays, HomecomingFilm and 27 more | rubble raining down after a hit | -39.2 |  | 4.0 s | 6 |
| Whirl | HomeWays, SetsArcade, SetsBundle and 8 more | a pull or a spin | -41.2 |  | 1.3 s | 6 |
| FeatherFlutter | EventEclipse, EventStorm, EventWays and 33 more | feathers and small wings close to the lens | -41.2 |  | 2.0 s | 6 |
| SpeedRush | SetsArcade, SetsForge, SetsJets and 2 more | a Workshop upgrade: speed | -41.4 |  | 1.0 s | 6 |
| ClothRush | EventEclipse, EventFilm, EventStorm and 34 more | clothes and wings tearing in the wind | -41.7 |  | 3.0 s | 6 |

## Buttons and money: at most -28 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| BannerSlam | HomecomingFilm, AllOfThem, RevealBeats and 4 more | its tag slams on | -28.4 |  | 2.2 s | 6 |
| Notify | AudioController, ClientBootstrap, TrainingClient and 6 more | an upgrade can be paid now, an offer | -33.7 |  | 1.5 s | 6 |
| Purchase | AudioController | something is bought | -34.8 |  | 1.5 s | 3 |
| CoinGain | AudioController, HomecomingFilm, TrainingClient and 3 more | money comes in; the training's pay | -36.5 |  | 0.7 s | 4 |
| BannerDrop | WakeReveal, LuckBanner | the luck banner falls | -39.4 |  | 1.2 s | 6 |
| UIOpen | ScreenManager | a window opens | -40.3 |  | 0.4 s | 6 |
| UIClose | ScreenManager | a window closes | -40.5 |  | 0.5 s | 6 |
| UIError | AudioController, FlightClient, TrainingClient and 3 more | a refused buy or claim | -48.4 |  | 0.4 s | 6 |
| UIClick | AudioController, HUDController, PetMenuLife and 13 more | every button | -51.5 |  | 0.1 s | 3 |

## A loop or a bed: at most -33 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| BedIce | SetsPhoenix | the ice cave: tonal wind, single drops that echo | -33.1 | -41.7 | 43 s | 1, crossing |
| BedRavens | SetsRavens | the dark wood: steady wind and a whispering, almost sung wind | -34.0 | -41.4 | 36 s | 1, crossing |
| BedStars | SetsStars, Ascended | the sky between the stars: a high glow an octave down, wind chimes far away | -34.1 | -41.9 | 40 s | 1, crossing |
| BedHangar | SetsJets | the hangar: machines and air of an aircraft carrier | -34.1 | -40.3 | 45 s | 1, crossing |
| AmbienceHub | AudioController | the hub's birds | -38.1 | -68.0 | 51 s | 1 |
| TornadoLoop | EventStorm, SetsFusion, Epic and 1 more | a turning column of wind or light | -38.4 | -43.9 | 25 s | 1 |
| BedMoon | SetsMoon | the empty moon: a deep hum and, very soft, a crystal glow two octaves down so that a phone has something to play | -38.7 | -41.3 | 47 s | 1, crossing |
| BedGlass | SetsGlass | the frozen moment: one singing glass | -38.8 | -42.9 | 84 s | 1, crossing |
| WindHiss | EventStorm, EventWays, SetsCallBack and 6 more | wind of a storm, in films | -38.9 | -39.4 | 4 s | 1 |
| BedOlympus | SetsOlympus | high above the world: birds of the mountain, far away | -39.0 | -42.8 | 40 s | 1, crossing |
| BedLagoon | SetsLagoon | the lagoon: water that laps at a jetty, surf and gulls far away | -39.2 | -45.5 | 58 s | 1, crossing |
| BedDawn | SetsDawn | the dark before the first morning: a soft, slow wind | -39.3 | -42.9 | 22 s | 1, crossing |
| BedStorm | FusionWays, SetsFusion, SetsThunder and 7 more | inside the storm | -39.3 | -44.4 | 35 s | 1, crossing |
| BedForge | SetsForge, Divine | the forge under the volcano | -39.9 | -44.2 | 42 s | 1, crossing |
| MeadowBed | FallEndingsStar | falling star, last ending: birds over the meadow before the star falls. From 24.9 s, where they sing most: -31 LUFS in the 3.3 s the film plays | -40.2 | -47.5 | 71 s | 1, crossing |
| BedSky | GiftWays, SetsCallBack, SetsGift and 10 more | high open air | -40.8 | -48.7 | 92 s | 1, crossing |
| BedArcade | SetsArcade | inside the game: the hum of an old screen | -41.3 | -42.8 | 52 s | 1, crossing |
| BedTomb | SetsTomb | the tomb: wind that whistles over sand, a low draught in the halls under it | -41.5 | -45.5 | 36 s | 1, crossing |
| BedVoid | Cosmic, Eternal, Primordial and 2 more | outer space, the Secret world's black | -41.7 | -45.4 | 77 s | 1, crossing |
| BedGrove | SetsGrove | the forest at night: drops, crickets, frogs at a creek | -42.0 | -45.4 | 56 s | 1, crossing |
| GlideWind | EventFilm, GiftWays, OpeningFilm and 6 more | the glide-out | -42.1 | -42.6 | 4 s | 1 |
| BedTemple | SetsBundle, SetsHall, Sacred | Olympus, holy places | -42.4 | -43.9 | 52 s | 1, crossing |
| FallWind | GiftWays, OpeningFilm, WindTunnel and 5 more | the fall, the wind tunnel | -44.5 | -47.4 | 18 s | 1 |
| WindLoop | AudioController, FlightClient, WakeReveal | the whole flight, louder with speed | -44.6 | -46.8 | 18 s | 1 |
| RainLoop | SetsRainbow, EventArrival, FallEndingsStar | heavy rain round the camera | -44.8 | -45.4 | 67 s | 1 |
| EmbersLoop | EventWays, RevealWayFire, Mythic and 1 more | a fire close by, embers in the air | -46.0 | -48.6 | 140 s | 1 |

## Music of a film: at most -21.5 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| CueMoon | SetsMoon | music of the Moon film: almost nothing, one warm swell | -21.6 | -26.9 | 110 s | 1, crossing |
| CueGrove | SetsGrove | music of the World Tree film: a light elf dance at exactly 120 beats a minute, the beat the film is cut on | -21.9 | -27.2 | 89 s | 1, crossing |
| CueLagoon | SetsLagoon | music of the Starsea film: whistling, ukulele and piano, lazy and funny, then the whole band | -22.4 | -26.9 | 128 s | 1, crossing |
| CueJets | SetsJets | music of the Jets film: a countdown that bursts open | -22.9 | -28.5 | 137 s | 1, crossing |
| CueArcade | SetsArcade | music of the Arcade film: chip tune that opens into a wide one | -23.1 | -26.9 | 115 s | 1, crossing |
| CueOlympus | SetsOlympus | music of the Olympus film: ceremonial brass and choir | -23.5 | -28.0 | 119 s | 1, crossing |
| CueRavens | SetsRavens | music of the Ravens film: tension, a breath, a blow | -23.5 | -28.1 | 140 s | 1, crossing |
| CueStars | SetsStars, RevealWayFire | music of the Stars film: wonder that grows into a full theme | -23.7 | -26.7 | 170 s | 1, crossing |
| CueGlass | SetsGlass | music of the Glass film: frozen and shimmering, then bright and rushing | -24.1 | -27.5 | 139 s | 1, crossing |
| CueRainbow | SetsRainbow | music of the Rainbow film: playful, light, runs from the first second | -24.2 | -27.9 | 149 s | 1, crossing |
| CueTomb | SetsTomb | music of the Sandglass film: a desert rush on drums | -24.3 | -27.5 | 156 s | 1, crossing |
| CueFusion | FusionWays, SetsFusion, Supreme | many pets become one, the diamond | -24.4 | -27.6 | 31 s | 1, crossing |
| CueGift | FrostIntro, GiftWays, SetsGift and 1 more | a gift falls from the sky and opens | -24.5 | -29.4 | 128 s | 1, crossing |
| CuePhoenix | SetsPhoenix, Primordial | music of the Phoenix film: tender, then soaring with choir | -24.5 | -26.2 | 94 s | 1, crossing |
| CueMythic | Eternal, Mythic | the eclipse, the clock of ages | -25.0 | -28.6 | 61 s | 1, crossing |
| CueDawn | SetsDawn | music of the First Light film: hushed voices and strings, a held breath, then the whole choir and orchestra | -25.1 | -27.1 | 81 s | 1, crossing |
| CueHero | WorkshopFilm, Ascended | a hero's entrance | -25.2 | -29.0 | 30 s | 1, crossing |
| CueHome | HomecomingFilm | coming home, the pets run up | -25.3 | -29.1 | 138 s | 1, crossing |
| CueSecret | Secret | the broken sky, the spirit | -25.6 | -28.3 | 121 s | 1, crossing |
| CueMagic | RevealRamp | the Uncommon reveal, all of it (owner, 2026-12-27: "Remove the ... tribal music make it more magical and less creepy") | -25.7 | -28.7 | 155 s | 1, crossing |
| CueThunder | EventStorm, EventWays, SetsThunder | music of the Thunder film: danger, then triumph | -25.7 | -28.7 | 115 s | 1, crossing |
| CueDread | RevealRamp | something huge is in the clouds | -25.8 | -28.7 | 31 s | 1, crossing |
| CueChase | FallOpenings | the dive, the hand, the fall | -25.9 | -28.1 | 80 s | 1, crossing |
| CueAftermath | FallEndings, FallEndingsStar, FallFilm | after the fall: hurt, but not alone | -25.9 | -29.2 | 30 s | 1, crossing |
| CueForge | SetsForge, RevealWayRope | the wing upgrade in the colossal forge | -26.0 | -28.6 | 169 s | 1, crossing |
| CueLegendary | Cosmic, Legendary | Olympus, the star that bursts | -26.1 | -28.2 | 47 s | 1, crossing |
| CueEpic | EventFilm, EventWays, OpeningFilm and 3 more | the sun opens, the world tree, the first big flight | -26.1 | -28.6 | 145 s | 1, crossing |
| CueWonder | EventEclipse, EventFrost, EventWays and 5 more | a new pet's world, the Hall of Souls, a new horizon | -26.3 | -28.5 | 34 s | 1, crossing |
| CueCalm | WorkshopFilm, FallOpenings, Celestial and 1 more | calm skies, the flight before the storm, the mothership's light | -27.5 | -29.3 | 124 s | 1, crossing |

## The playlist: at most -23 LUFS

| Key | Who plays it | When | Loudest | Middle | Length | At once |
|---|---|---|---|---|---|---|
| MusicHub3 | AudioController | hub and training | -23.4 | -29.1 | 165 s | 1, crossing |
| MusicFrost3 | AudioController | while Boreas is there | -24.1 | -30.9 | 119 s | 1, crossing |
| MusicWinter | AudioController | hub and training, in Frostfall's two weeks | -24.1 | -28.7 | 83 s | 1, crossing |
| MusicHub2 | AudioController | hub and training | -24.2 | -29.3 | 112 s | 1, crossing |
| MusicHub4 | AudioController | hub and training | -24.5 | -29.0 | 99 s | 1, crossing |
| MusicMyth2 | AudioController | flight, sections 11 to 13 | -25.2 | -28.3 | 141 s | 1, crossing |
| MusicFrost4 | AudioController | while Boreas is there | -25.2 | -28.0 | 101 s | 1, crossing |
| MusicFrost2 | AudioController | while Boreas is there | -25.3 | -28.8 | 103 s | 1, crossing |
| MusicStars1 | AudioController | flight, sections 4 to 6 | -25.6 | -28.6 | 167 s | 1, crossing |
| MusicFlight2 | AudioController | flight, sections 1 to 3 | -25.7 | -28.8 | 127 s | 1, crossing |
| MusicStars2 | AudioController | flight, sections 4 to 6 | -25.8 | -28.8 | 155 s | 1, crossing |
| MusicFrost1 | AudioController | while Boreas is there | -25.9 | -29.2 | 82 s | 1, crossing |
| MusicDawn2 | AudioController | flight, sections 14 to 16 | -26.2 | -28.6 | 156 s | 1, crossing |
| MusicSpace2 | AudioController | flight, sections 7 to 10 | -26.3 | -29.0 | 144 s | 1, crossing |
| MusicMyth1 | AudioController | flight, sections 11 to 13 | -26.4 | -29.0 | 116 s | 1, crossing |
| MusicFlight | AudioController | flight, sections 1 to 3 | -26.5 | -29.1 | 120 s | 1, crossing |
| MusicHub | AudioController | hub and training | -26.5 | -28.8 | 104 s | 1, crossing |
| MusicSpace1 | AudioController | flight, sections 7 to 10 | -26.9 | -28.9 | 144 s | 1, crossing |
| MusicDawn1 | AudioController | flight, sections 14 to 16 | -27.0 | -28.9 | 122 s | 1, crossing |

## The files themselves

By ffmpeg (EBU R128), before any volume of ours. Studio hands out one channel: a stereo file can be up to 3 dB louder than this.

| Asset id | Length | Loudness, LUFS | True peak, dBTP | In |
|---|---|---|---|---|
| 15675032796 | 0.1 s | - | -5.6 | UIClick |
| 15675059323 | 0.4 s | - | -5.9 | UIOpen, UIClose |
| 9119717950 | 0.3 s | - | -7.1 | UIError |
| 9126073318 | 1.6 s | -24.5 | -17.8 | Purchase |
| 9126076030 | 0.9 s | -33.9 | -14.3 | CoinGain, TimingGood |
| 17208361335 | 1.5 s | -22.3 | -5.7 | Notify |
| 9126072453 | 1.4 s | -23.1 | -11.9 | BannerDrop, TimingPerfect |
| 9040476898 | 2.6 s | -15.7 | -1.3 | BannerSlam, EventStart, Fanfare |
| 9119717523 | 0.2 s | - | -2.1 | TimingTick |
| 9119718889 | 0.6 s | -29.5 | -7.6 | TimingMiss |
| 9113551901 | 1.1 s | -28.7 | -11.6 | LaunchThump |
| 1837829309 | 5.5 s | -21.7 | -1.8 | LaunchThump, HitBoom |
| 9125805579 | 1.1 s | -25.7 | -13.1 | LaunchWhoosh |
| 9119413023 | 17.8 s | -31.6 | -17.7 | WindLoop |
| 9116394545 | 1.4 s | -43.5 | -31.9 | RingChime |
| 9113042060 | 0.8 s | -33.5 | -13.5 | RingBody, LandingBoom |
| 9126073001 | 1.2 s | -30.2 | -20.2 | PickupChime, WingCrystal |
| 9114458645 | 0.7 s | -42.3 | -23.3 | PickupBody, BodyThud |
| 9114277757 | 1.0 s | -25.5 | -7.6 | CloudHit |
| 9126229255 | 1.0 s | -15.7 | -5.7 | CloudShatter |
| 9120749311 | 2.2 s | -23.0 | -1.8 | StaminaSputter |
| 9119913337 | 1.2 s | -11.2 | -2.2 | GateShatter |
| 9113080773 | 1.9 s | -23.3 | -8.4 | DiveWhoosh, Whirl |
| 9125965053 | 0.8 s | -25.8 | -5.9 | LandingBoom, HitSub, Whack |
| 9116418035 | 3.3 s | -28.2 | -15.5 | LandingChime, WakeChime, FxHaloWake |
| 9120778936 | 0.4 s | - | -11.9 | WingFlap, WingSoft |
| 9120779671 | 0.4 s | -31.3 | -4.7 | WingFlapBig |
| 9113069681 | 0.8 s | -28.9 | -15.8 | WingJet, WingMetal |
| 9113716768 | 2.2 s | -27.4 | -6.1 | WingLeather, WingUnfurl |
| 9114619221 | 2.7 s | -36.4 | -15.3 | WingGlass, CrystalRing |
| 9120080336 | 0.7 s | -29.6 | -3.8 | WingPaper, RibbonUnwrap |
| 9119462099 | 18.0 s | -30.8 | -16.7 | FallWind, BedSky |
| 138232461248150 | 0.6 s | -21.7 | -0.9 | Heartbeat |
| 9114554949 | 0.9 s | -43.4 | -29.1 | BreathIn |
| 9114279576 | 1.1 s | -30.8 | -17.8 | PetGreet |
| 9120442381 | 0.8 s | -33.9 | -10.5 | RevealPop |
| 9045294353 | 4.9 s | -16.1 | -1.2 | RevealLegendary |
| 1839901345 | 5.0 s | -21.4 | -6.5 | RevealMythic |
| 1837997313 | 7.7 s | -11.8 | -0.6 | RevealSecret |
| 9113959343 | 1.0 s | -25.4 | -6.1 | EggCrack |
| 9116411685 | 2.4 s | -21.3 | -4.9 | PowerUp, Charge |
| 126714803062529 | 2.0 s | -20.1 | -1.4 | StormGust |
| 84516236445575 | 4.0 s | -11.5 | -1.3 | WindHiss, GlideWind |
| 96749487900186 | 0.6 s | -28.3 | -1.4 | CloudCrackle |
| 9120010349 | 2.2 s | -26.3 | -8.4 | ForgeWhoomph |
| 9125646918 | 1.8 s | -38.8 | -24.5 | WingGrow |
| 9126228457 | 1.4 s | -20.6 | -3.3 | SpeedRush |
| 9116395089 | 2.5 s | -38.3 | -25.7 | GlideShimmer |
| 9118034980 | 2.3 s | -33.2 | -13.4 | FxFeatherTrail |
| 9113702955 | 0.6 s | -32.1 | -18.1 | FxFlapBurst, BreathPuff, Pfff, SighOut |
| 9116394876 | 2.0 s | -33.0 | -21.5 | FxWingAura |
| 9125646705 | 1.9 s | -29.1 | -15.4 | FxMythicPlumage |
| 9043322996 | 104.3 s | -18.4 | -1.6 | MusicHub |
| 9043323481 | 111.9 s | -19.6 | -2.2 | MusicHub2 |
| 1839924352 | 165.3 s | -21.9 | -0.9 | MusicHub3 |
| 9042074537 | 98.6 s | -22.5 | -3.1 | MusicHub4 |
| 1837824805 | 120.1 s | -13.4 | 0.4 | MusicFlight |
| 1842036004 | 126.8 s | -18.4 | -1.2 | MusicFlight2 |
| 9043541619 | 166.7 s | -21.7 | -3.7 | MusicStars1 |
| 1842186397 | 154.9 s | -21.6 | -4.0 | MusicStars2, CueMagic |
| 9042799548 | 143.6 s | -16.6 | -1.4 | MusicSpace1 |
| 9043467624 | 144.2 s | -16.9 | -1.3 | MusicSpace2 |
| 9042798478 | 116.4 s | -15.5 | -1.1 | MusicMyth1 |
| 9043657042 | 140.5 s | -17.0 | -1.4 | MusicMyth2 |
| 9042798921 | 121.6 s | -16.4 | -1.6 | MusicDawn1 |
| 9045286084 | 156.3 s | -21.6 | -3.6 | MusicDawn2 |
| 9038460626 | 82.3 s | -21.6 | -3.3 | MusicFrost1 |
| 9038459639 | 103.4 s | -19.6 | -1.8 | MusicFrost2 |
| 9038460178 | 118.5 s | -23.9 | -2.3 | MusicFrost3 |
| 9038460863 | 100.6 s | -28.8 | -13.0 | MusicFrost4 |
| 9038462201 | 82.7 s | -21.8 | -2.6 | MusicWinter |
| 9112805592 | 50.5 s | -15.4 | -7.6 | AmbienceHub |
| 1837834284 | 4.0 s | -20.5 | -2.1 | RiserShort, RiserLong |
| 9043343896 | 2.1 s | -21.5 | -2.5 | RiserShort |
| 9046338511 | 3.1 s | -24.3 | -7.2 | RiserShort |
| 1837834390 | 4.0 s | -18.6 | -2.4 | RiserLong |
| 9043343295 | 4.1 s | -22.8 | -3.9 | RiserLong |
| 9125626856 | 3.1 s | -18.6 | -1.7 | RiserReverse |
| 1843029045 | 5.5 s | -23.7 | -2.9 | RiserReverse |
| 9118159373 | 3.2 s | -23.4 | -7.4 | RiserReverse |
| 1843027363 | 4.4 s | -10.8 | -0.9 | HitSub |
| 100032818568787 | 5.2 s | -19.2 | -0.9 | HitSub |
| 9126102402 | 5.7 s | -16.9 | -0.8 | HitBoom, TimeResume |
| 1843023298 | 4.9 s | -18.5 | -1.6 | HitBoom, HitBraam, HitCrater |
| 96452453858384 | 10.7 s | -14.6 | -0.4 | HitBraam |
| 132341177310178 | 9.5 s | -13.3 | -0.5 | HitBraam |
| 99314407106997 | 9.8 s | -15.8 | -0.3 | HitBraam |
| 1837829481 | 6.9 s | -19.1 | -0.1 | HitMetal |
| 9113445305 | 1.4 s | -21.5 | -8.4 | HitMetal |
| 9114225758 | 6.2 s | -22.0 | -5.0 | HitMetal |
| 9116892160 | 7.1 s | -21.4 | -4.6 | HitMetal |
| 9118763343 | 4.3 s | -13.3 | 0.1 | HitGlass |
| 9114590297 | 3.4 s | -22.8 | -4.4 | HitGlass |
| 9114589178 | 3.8 s | -18.4 | 0.0 | HitGlass |
| 9120021540 | 12.9 s | -21.2 | -4.1 | HitThunder1 |
| 9126083117 | 10.2 s | -24.1 | -7.7 | HitThunder1 |
| 9120021794 | 10.8 s | -23.7 | -3.4 | HitThunder2 |
| 9126082854 | 5.1 s | -24.1 | -7.4 | HitThunder2 |
| 9118614717 | 3.0 s | -17.5 | -2.5 | HitCrater |
| 9114221261 | 4.3 s | -24.6 | -7.7 | HitCrater |
| 9113220677 | 3.2 s | -25.3 | -6.2 | HitCrater |
| 9116384485 | 3.2 s | -15.3 | -1.1 | HitMagic |
| 9116384473 | 3.2 s | -16.7 | -0.8 | HitMagic |
| 9116395085 | 4.5 s | -38.3 | -25.8 | HitMagic |
| 9113564874 | 0.7 s | -23.2 | -2.8 | Whack |
| 9113513328 | 1.1 s | -32.2 | -7.0 | Whack |
| 9126198627 | 1.1 s | -33.0 | -8.4 | Whack |
| 9120716440 | 1.9 s | -18.0 | -3.3 | WhooshFast, TimeResume |
| 9126229488 | 1.3 s | -15.3 | -4.4 | WhooshFast |
| 9120704978 | 0.4 s | -28.8 | -16.2 | WhooshFast |
| 9040280289 | 4.1 s | -13.7 | -0.7 | WhooshBig |
| 1837068165 | 4.4 s | -17.2 | -1.1 | WhooshBig |
| 9114888034 | 2.5 s | -23.9 | -9.1 | WhooshBig |
| 9120704346 | 3.1 s | -20.1 | -1.8 | WhooshLow |
| 107073250463751 | 3.5 s | -14.0 | -0.8 | WhooshLow |
| 9114159112 | 2.1 s | -19.2 | -6.2 | WhooshBy |
| 9126231262 | 3.1 s | -25.6 | -7.8 | WhooshBy |
| 9126013382 | 0.5 s | -22.5 | -4.5 | WhipPan |
| 9120704522 | 0.4 s | - | -18.0 | WhipPan |
| 9113984056 | 5.3 s | -39.5 | -19.8 | MonsterBreath |
| 9125357316 | 2.7 s | -30.8 | -11.1 | MonsterBreath |
| 9113952398 | 3.2 s | -28.2 | -18.4 | PetYelp |
| 9114684818 | 3.0 s | -21.6 | -8.4 | PetJoy |
| 9113984347 | 1.6 s | -28.8 | -14.5 | PetJoy |
| 9113907064 | 6.6 s | -25.5 | -8.7 | SpiritCall |
| 9042735551 | 4.3 s | -28.6 | -12.3 | SpiritCall |
| 9113802327 | 4.5 s | -33.7 | -19.2 | SpiritCall |
| 9120769684 | 2.7 s | -22.9 | -3.4 | FeatherFlutter |
| 9116380049 | 3.3 s | -47.8 | -28.9 | FeatherFlutter |
| 9113993321 | 3.4 s | -31.6 | -4.4 | FeatherFlutter |
| 9117235622 | 2.6 s | -19.9 | -0.7 | WingUnfurl |
| 9119069259 | 1.5 s | -40.1 | -23.8 | WingUnfurl, RibbonUnwrap |
| 9120772394 | 3.4 s | -15.1 | 0.0 | WingSlam |
| 9120773590 | 3.4 s | -12.8 | 0.1 | WingSlam |
| 9120776257 | 1.7 s | -28.4 | -7.1 | WingSlam |
| 9114461836 | 3.6 s | -27.2 | -4.2 | ClothRush |
| 9114461312 | 3.6 s | -45.0 | -21.6 | ClothRush |
| 9114034463 | 3.9 s | -24.0 | -2.1 | RockDebris |
| 9118657619 | 4.3 s | -24.5 | -5.9 | RockDebris |
| 9119049816 | 2.7 s | -33.5 | -0.6 | RockDebris |
| 9114793035 | 2.9 s | -15.6 | -1.7 | ChainRattle |
| 9113764229 | 2.4 s | -13.4 | -0.8 | ChainRattle |
| 9116316301 | 13.5 s | -27.9 | -14.3 | MoltenPour |
| 9118884046 | 2.5 s | -18.3 | -5.6 | MoltenPour |
| 9112822943 | 42.0 s | -17.7 | -2.0 | MoltenPour, BedForge |
| 9113807062 | 4.7 s | -22.0 | -7.6 | StoneRise |
| 9113223222 | 6.1 s | -31.6 | -14.6 | StoneRise |
| 9118667548 | 4.0 s | -32.2 | -9.1 | StoneRise |
| 9118748093 | 35.2 s | -30.6 | -15.0 | BedStorm |
| 9113286969 | 37.0 s | -45.9 | -24.0 | BedStorm |
| 9114057128 | 92.0 s | -50.9 | -28.6 | BedSky |
| 9125728315 | 47.5 s | -19.7 | -9.0 | BedSky |
| 9112780561 | 49.0 s | -34.3 | -17.3 | BedForge, EmbersLoop |
| 9116316315 | 16.5 s | -27.6 | -14.6 | BedForge |
| 9114792221 | 52.3 s | -21.7 | -6.7 | BedTemple |
| 9125601729 | 27.2 s | -18.7 | -5.7 | BedTemple |
| 9112795571 | 76.8 s | -29.2 | -6.2 | BedTemple, BedVoid |
| 9125440167 | 47.1 s | -30.2 | -13.9 | BedVoid |
| 9119392620 | 46.7 s | -35.5 | -17.5 | BedVoid |
| 9112793875 | 67.2 s | -35.0 | -18.2 | RainLoop |
| 9112855479 | 47.2 s | -30.6 | -14.3 | RainLoop |
| 84505057446001 | 140.1 s | -36.2 | -16.9 | EmbersLoop |
| 9126232239 | 24.6 s | -18.0 | -2.8 | TornadoLoop |
| 9125742111 | 18.0 s | -25.1 | -8.2 | TornadoLoop |
| 118622078248534 | 8.0 s | -17.5 | -2.3 | TornadoLoop |
| 9042189669 | 123.6 s | -25.7 | -8.7 | CueCalm |
| 1845196851 | 30.6 s | -17.4 | -1.9 | CueDread |
| 9040161364 | 80.1 s | -15.1 | -0.6 | CueChase |
| 9045879216 | 29.8 s | -24.4 | -9.1 | CueAftermath |
| 91966072704700 | 168.9 s | -22.5 | -8.2 | CueForge |
| 128146142461588 | 30.0 s | -15.3 | -0.7 | CueHero |
| 1835881576 | 34.0 s | -14.7 | -1.2 | CueWonder |
| 1847791599 | 145.1 s | -15.6 | -1.0 | CueEpic |
| 9038841123 | 47.2 s | -17.1 | -1.9 | CueLegendary |
| 1841703872 | 61.0 s | -19.2 | -1.4 | CueMythic |
| 9038328601 | 121.3 s | -15.6 | -1.0 | CueSecret |
| 1845429840 | 30.8 s | -16.2 | -1.5 | CueFusion |
| 119189558851212 | 127.5 s | -18.5 | -1.2 | CueGift |
| 111665810991747 | 137.8 s | -18.7 | -5.0 | CueHome |
| 9120081373 | 2.8 s | -33.0 | -13.8 | RibbonUnwrap |
| 9125445731 | 4.6 s | -18.2 | -3.6 | GiftFall |
| 9120704341 | 3.4 s | -20.1 | -1.8 | GiftFall |
| 9114428748 | 5.4 s | -19.1 | -2.2 | GiftFall, FireWings |
| 9114684964 | 3.4 s | -32.9 | -14.1 | CrowdPets |
| 9117236946 | 2.7 s | -32.3 | -19.2 | CrowdPets |
| 9114684660 | 4.0 s | -21.2 | -7.5 | CrowdPets |
| 122308667980873 | 2.8 s | -18.4 | -1.1 | SparkleRise |
| 9125635650 | 3.8 s | -13.8 | -1.6 | SparkleRise |
| 9040287613 | 3.2 s | -15.2 | -0.9 | ChoirHit |
| 9040287976 | 2.6 s | -16.5 | -1.4 | ChoirHit |
| 1848177419 | 6.6 s | -14.2 | -1.2 | ChoirHit |
| 1841760097 | 7.1 s | -25.1 | -10.9 | ChoirHit, ChoirSwell |
| 1841724780 | 13.5 s | -24.4 | -9.7 | ChoirSwell |
| 87374708139079 | 3.2 s | -16.9 | -2.1 | HarpGliss |
| 112960929695096 | 7.0 s | -20.8 | -1.0 | BellToll |
| 1836918964 | 5.4 s | -31.0 | -16.9 | BellToll |
| 1835336539 | 6.1 s | -15.6 | -4.8 | BellToll |
| 118248425837230 | 3.4 s | -18.6 | -2.1 | CrystalRing |
| 113507793432579 | 2.2 s | -13.8 | -1.2 | TimeStop |
| 9120059060 | 2.7 s | -20.1 | -1.2 | TimeStop |
| 108077175099712 | 2.0 s | -17.0 | -0.8 | TimeResume |
| 9125616715 | 1.2 s | -22.5 | -7.1 | FireWings |
| 9114444126 | 0.9 s | -17.5 | -2.6 | FireWings |
| 9114446277 | 1.5 s | -20.1 | -5.8 | FireWings |
| 9042207810 | 149.3 s | -18.9 | -1.5 | CueRainbow |
| 95246433148695 | 2.8 s | -18.2 | -1.0 | HarpNote |
| 9120591281 | 15.2 s | -23.8 | -3.9 | SurfRide |
| 9126173729 | 14.7 s | -25.2 | -5.7 | SurfRide |
| 9113548779 | 17.9 s | -23.9 | -4.2 | SurfRide |
| 9120585252 | 3.6 s | -20.1 | -5.7 | WaterSplash |
| 9120650742 | 3.7 s | -29.9 | -15.2 | WaterSplash |
| 9043171221 | 115.0 s | -14.5 | 0.1 | CueThunder |
| 9126066473 | 4.7 s | -22.1 | -7.6 | BoltStrike |
| 9116277729 | 1.6 s | -11.7 | -2.5 | BoltStrike |
| 9126069487 | 4.9 s | -22.5 | -6.1 | BoltStrike |
| 9119992841 | 19.9 s | -22.9 | -5.1 | BoltHold |
| 9114237736 | 4.6 s | -31.8 | -2.4 | BoltHold |
| 9125518871 | 1.2 s | -23.8 | -10.0 | ZapDash |
| 9118068265 | 0.9 s | -23.5 | -11.0 | ZapDash |
| 9112796614 | 44.5 s | -27.3 | -6.4 | BedHangar |
| 9112740168 | 36.0 s | -41.1 | -19.4 | BedHangar |
| 9045934083 | 136.8 s | -20.0 | -1.4 | CueJets |
| 9118329245 | 2.1 s | -24.8 | -9.0 | RobotArm |
| 9125925349 | 3.0 s | -20.8 | -5.0 | RobotArm |
| 9116673678 | 1.5 s | -12.1 | 0.8 | ClampLock |
| 9116728377 | 1.2 s | -25.6 | -8.3 | ClampLock |
| 9118478749 | 1.1 s | -11.8 | 0.8 | ClampLock |
| 9119612428 | 8.9 s | -16.7 | -4.1 | TurbineSpool |
| 9125772427 | 9.4 s | -18.6 | -5.1 | TurbineSpool |
| 90961854725682 | 0.5 s | -7.2 | -1.5 | CountBeep |
| 9114429740 | 8.8 s | -19.1 | -2.4 | Afterburner |
| 9120007971 | 2.0 s | -16.4 | -6.3 | Afterburner |
| 9125975411 | 8.3 s | -30.7 | -13.7 | Afterburner |
| 86235382347768 | 6.0 s | -17.4 | -0.5 | SonicBoom |
| 9045206973 | 7.7 s | -15.1 | -1.6 | SonicBoom |
| 9125975400 | 13.1 s | -30.4 | -12.4 | SonicBoom |
| 9112777512 | 46.8 s | -25.1 | -8.3 | BedMoon |
| 9125602541 | 36.0 s | -22.3 | -9.4 | BedMoon |
| 9044924006 | 110.5 s | -22.0 | -5.7 | CueMoon |
| 9125965076 | 1.2 s | -23.8 | -1.5 | MoonStep |
| 9113246174 | 1.3 s | -29.3 | -6.3 | MoonStep |
| 83454718164715 | 3.2 s | -15.0 | -0.9 | CrystalPing |
| 9125611291 | 5.9 s | -15.1 | 0.3 | CrystalGrow |
| 9125611312 | 6.3 s | -14.0 | 2.2 | CrystalGrow |
| 9114618930 | 4.1 s | -31.9 | -12.6 | CrystalGrow |
| 9125602729 | 39.5 s | -21.6 | -8.8 | BedStars |
| 9120749909 | 43.2 s | -33.1 | -14.4 | BedStars |
| 1840017377 | 169.8 s | -19.7 | -2.4 | CueStars |
| 97308967610273 | 2.4 s | -14.6 | -1.2 | StarPing, MushroomDrum, LightChirp |
| 9125635667 | 4.6 s | -22.4 | -5.6 | StarLine |
| 9125635649 | 3.6 s | -21.6 | -4.9 | StarLine |
| 9125635247 | 3.8 s | -20.7 | -4.1 | StarLine |
| 9125635442 | 3.5 s | -19.2 | -3.8 | StarLine |
| 9113732233 | 43.0 s | -27.9 | -9.7 | BedIce |
| 9120526768 | 30.3 s | -45.2 | -9.7 | BedIce |
| 9112903101 | 21.1 s | -45.0 | -7.4 | BedIce |
| 1837460166 | 93.7 s | -19.6 | -2.2 | CuePhoenix |
| 9114858588 | 3.7 s | -19.6 | -0.1 | IceCrack |
| 9114856749 | 1.4 s | -26.5 | -5.3 | IceCrack |
| 9114856215 | 2.0 s | -23.2 | -4.9 | IceBurst |
| 9114858605 | 5.6 s | -14.6 | 0.0 | IceBurst |
| 9114863531 | 5.0 s | -26.3 | -6.1 | IceBurst |
| 9113802218 | 3.7 s | -30.1 | -15.0 | IceBreath |
| 9113045715 | 2.3 s | -21.7 | -7.2 | IceBreath |
| 139670743092849 | 1.1 s | -10.3 | -1.5 | PhoenixChirp, LightChirp |
| 9117889959 | 4.1 s | -24.3 | -11.8 | PhoenixCry |
| 9125598512 | 2.4 s | -22.2 | -14.2 | PhoenixCry |
| 9112889325 | 52.5 s | -47.2 | -32.8 | BedArcade |
| 9112889082 | 36.0 s | -47.0 | -33.2 | BedArcade |
| 9045964744 | 114.9 s | -15.0 | 0.2 | CueArcade |
| 81164860564229 | 0.2 s | - | -1.0 | ArcadeJump |
| 79396549862108 | 0.5 s | -7.7 | -1.0 | ArcadeCoin |
| 80767869446522 | 0.8 s | -13.5 | -1.0 | ArcadePower |
| 121493807525299 | 0.1 s | - | -1.0 | ArcadeCount |
| 127160824222407 | 1.9 s | -15.8 | -1.0 | ArcadeWin |
| 9114228774 | 36.0 s | -33.0 | -9.3 | BedRavens |
| 9125440168 | 34.5 s | -41.4 | -23.0 | BedRavens |
| 1837116989 | 140.0 s | -17.1 | -0.7 | CueRavens |
| 9118066675 | 1.3 s | -22.6 | -10.1 | RavenCaw |
| 9125738421 | 8.4 s | -31.4 | -12.2 | RavenFlock |
| 9118067223 | 3.5 s | -17.1 | -4.3 | RavenFlock |
| 9125386819 | 5.5 s | -36.0 | -13.6 | RavenFlock |
| 9117326506 | 4.3 s | -21.1 | -9.1 | EyeOpen |
| 9114365483 | 2.3 s | -28.8 | -15.4 | EyeOpen |
| 9113080102 | 2.4 s | -20.2 | -7.3 | ShadowStep |
| 9125404609 | 3.9 s | -34.9 | -20.7 | ShadowStep |
| 9112832297 | 40.2 s | -48.7 | -31.9 | BedOlympus |
| 9113444532 | 70.8 s | -46.9 | -29.0 | BedOlympus, MeadowBed |
| 9043656044 | 119.4 s | -16.0 | 0.0 | CueOlympus |
| 140040910991452 | 2.6 s | -13.8 | -1.5 | TrumpetCall |
| 9118656994 | 5.3 s | -26.4 | -3.1 | StoneTurn |
| 9125883658 | 3.4 s | -26.2 | -7.0 | StoneTurn |
| 9119747138 | 1.3 s | -18.5 | 0.3 | SwordTouch |
| 9116224192 | 2.3 s | -25.7 | -3.8 | SwordTouch |
| 9118585250 | 3.2 s | -32.6 | -0.8 | MarbleCrack |
| 9118582588 | 3.7 s | -27.6 | -8.4 | MarbleCrack |
| 9117653543 | 2.8 s | -24.7 | -7.0 | MarbleCrack |
| 9117984812 | 3.0 s | -20.4 | -1.7 | FireBowl |
| 9114447022 | 1.3 s | -25.3 | -8.9 | FireBowl |
| 9114432358 | 5.9 s | -20.3 | -2.3 | FireBowl |
| 1840048588 | 84.1 s | -25.0 | -10.6 | BedGlass |
| 9038549837 | 138.8 s | -22.2 | -2.5 | CueGlass |
| 9118763010 | 5.0 s | -23.0 | -1.4 | GlassCrash |
| 9114615186 | 2.9 s | -21.3 | -4.3 | GlassCrash |
| 9114590265 | 5.0 s | -27.7 | -5.9 | GlassCrash |
| 9114597147 | 0.7 s | -28.2 | -8.7 | GlassStep |
| 9114610597 | 0.7 s | -38.8 | -14.5 | GlassStep |
| 73107199211205 | 3.6 s | -18.3 | -0.6 | GlassGather |
| 9118747524 | 36.0 s | -33.1 | -18.0 | BedTomb |
| 9114057104 | 37.4 s | -50.4 | -30.8 | BedTomb |
| 1840486625 | 156.1 s | -17.6 | -1.1 | CueTomb |
| 9118770932 | 13.3 s | -33.7 | -15.6 | SandPour |
| 9118029577 | 5.4 s | -37.0 | -20.9 | SandPour |
| 9119077661 | 4.5 s | -18.4 | 0.1 | CogTurn |
| 9116221175 | 7.3 s | -28.3 | -10.8 | CogTurn |
| 9114577367 | 11.4 s | -41.3 | -19.8 | CogTurn |
| 9112810704 | 56.0 s | -49.6 | -24.4 | BedGrove |
| 9113996155 | 41.9 s | -32.3 | -12.3 | BedGrove |
| 1840218247 | 89.1 s | -23.5 | -2.3 | CueGrove |
| 126941153454766 | 0.6 s | -16.9 | -1.0 | MushroomDrum, CeremonyDrum |
| 9120957949 | 2.3 s | -23.1 | -3.7 | LeafRush |
| 9114576499 | 2.2 s | -27.7 | -10.0 | LeafRush |
| 9120571364 | 57.8 s | -35.2 | -6.0 | BedLagoon |
| 9113592145 | 36.0 s | -23.9 | -5.9 | BedLagoon |
| 9039987814 | 128.0 s | -17.3 | -1.0 | CueLagoon |
| 9125405388 | 2.4 s | -23.9 | -3.9 | RodCreak |
| 9118709336 | 2.5 s | -29.2 | -7.8 | RodCreak |
| 9114451373 | 3.3 s | -17.6 | -5.7 | LineRun |
| 9125409816 | 4.3 s | -27.1 | -8.2 | BubbleRise |
| 9125408740 | 2.7 s | -18.2 | -1.7 | BubbleRise |
| 9125456190 | 2.3 s | -20.0 | -8.9 | FishCall |
| 9113906939 | 4.9 s | -30.6 | -16.2 | FishCall |
| 9114574159 | 21.6 s | -36.1 | -20.7 | BedDawn |
| 1845206779 | 80.7 s | -16.7 | -1.0 | CueDawn |
| 9118720191 | 2.6 s | -21.4 | -5.5 | RopePull |
| 9118709226 | 1.9 s | -25.0 | -9.3 | RopePull |
| 80945482981816 | 0.3 s | - | -1.0 | HueSplat |
| 102413072002727 | 0.9 s | -23.8 | -3.3 | HairFizz |
| 124110131283929 | 0.8 s | -20.0 | -1.0 | MoonBoing |
| 113720482138429 | 1.4 s | -24.9 | -1.7 | TeethChatter |
| 77199330622799 | 0.4 s | -18.3 | -1.0 | StoneSkip |
| 117708727759216 | 1.8 s | -15.6 | -4.0 | DizzyStars |
| 73343361921732 | 0.3 s | - | -1.0 | SmallCough |
| 134066061377999 | 2.2 s | -11.2 | -1.1 | StarWhistle |
| 90278378630299 | 2.4 s | -14.3 | -1.1 | IceSkate |
| 84398010678616 | 0.2 s | - | -1.0 | FingerFlick |
| 131618385684225 | 0.5 s | -12.4 | -1.0 | WoodCreak |
| 77286971264334 | 2.0 s | -18.8 | -1.2 | GiantSneeze |
| 89435681533922 | 0.4 s | -20.9 | -2.2 | TeethClack |
| 106240532686765 | 0.6 s | -15.0 | -1.0 | HeelSkid |
| 136159471099259 | 1.1 s | -14.1 | -1.8 | MetalNod |
| 9119918673 | 3.2 s | -30.8 | -8.6 | GlassTap |
| 9113384704 | 4.9 s | -28.9 | -8.6 | PillowPat, FeatherPat |
| 132471390786282 | 0.9 s | -21.1 | -2.6 | CloudTrot |
| 99936295804138 | 0.6 s | -18.2 | -4.5 | WetDogShake |
| 75191891383225 | 0.4 s | -10.0 | -1.0 | SlideWhistleDown |
| 108061024380708 | 1.7 s | -21.8 | -2.2 | SwellRush |
| 83465973990825 | 0.3 s | - | -1.5 | BalloonPop |
| 76668779546179 | 0.5 s | -16.6 | -1.0 | PawStep |
| 132452955091143 | 0.8 s | -22.5 | -1.1 | BoxSlam |
| 123393412225548 | 2.3 s | -18.9 | -3.4 | GiantInhale |
| 71955637473127 | 3.6 s | -13.7 | -2.1 | GiantBlow |
| 136813971427530 | 0.9 s | -23.1 | -1.0 | SnowBurst |
| 93537390790441 | 0.3 s | - | -1.3 | SnowStep |
| 121584428782019 | 0.3 s | - | -0.9 | Hiccup |
| 136606399773849 | 0.5 s | -15.6 | -1.0 | Gulp |
| 115471814968217 | 0.4 s | - | -1.0 | CorkSqueak |
| 106986702609502 | 0.3 s | - | -0.9 | CorkPop |
| 86352752113153 | 0.8 s | -9.8 | -1.0 | BoyGiggle |
| 87255978517908 | 1.3 s | -20.2 | -1.0 | FlameCatch |
| 81605609764796 | 0.5 s | -18.5 | -1.0 | CandleOut |
| 122512866774817 | 1.8 s | -22.3 | -1.0 | Purr |
| 9120790124 | 2.2 s | -10.1 | -3.8 | VoiceHowl |
| 9114300941 | 2.8 s | -21.7 | -4.0 | VoiceElephant |
| 9116302323 | 1.3 s | -18.0 | -6.6 | VoiceLion |
| 9120039885 | 1.3 s | -34.2 | -15.9 | VoiceTiger |
| 9117733732 | 1.7 s | -15.6 | -2.2 | VoiceBear |
| 9113985604 | 3.3 s | -20.4 | -6.3 | VoiceDragon |
| 9116291139 | 1.7 s | -23.7 | -5.8 | VoiceGrowl |
| 9113636724 | 0.7 s | -33.7 | -18.5 | VoiceBull |
| 9118876144 | 2.5 s | -26.3 | -7.3 | VoiceSeal |
| 9119065845 | 3.1 s | -16.9 | -2.0 | VoiceRam |
| 9125474870 | 1.3 s | -19.3 | -4.3 | VoiceScreech |
| 9125475729 | 1.4 s | -27.9 | -17.4 | VoiceHiss |
| 9114688047 | 1.2 s | -33.4 | -13.0 | VoiceCroak |
| 9113718194 | 2.0 s | -33.0 | -11.9 | VoiceMonkey |

Not measured, because their samples are not here (`sound_measure.py fetch` in Studio, then this again): none.
Too short or too soft for ffmpeg's loudness (it needs 0.4 s), so only their peak and the loudness as heard are known: 15675032796, 15675059323, 9119717950, 9119717523, 9120778936, 9120704522, 81164860564229, 121493807525299, 80945482981816, 73343361921732, 84398010678616, 83465973990825, 93537390790441, 121584428782019, 115471814968217, 106986702609502.
