# The 135 creatures (27 December, after the owner's big change; words in BIG_CHANGES_1227.md)

One line a creature. The Id, the rarity, the section, the colours (PetsConfig) and the animal stay; the design is new: an imposing monster, never a cute young animal. The rarer, the bigger, the more parts, plates, horns, wings or heads, and the more light. Two or three strong colours and ONE light each. Not gory. Every silhouette must be recognised as a black shape, and no two in one section may share a body plan and a pose.

- **Plan** = body: cat, dog, heavy (rhino, bear), hoof, raptor (two-legged bird), bird, drake (four legs and wings), wyvern (two legs and wings), serpent, fish, whale, kraken, insect, spider, crab, brute (stands on two legs, arms), mech, shell, lizard, saur.
- **Height** in studs beside a 5-stud player, by rarity: Common 5, Uncommon 5.5, Rare 6, Epic 6.5, Legendary 7, Mythic 7.5, Sacred 8, Divine 8.5, Celestial 9.5, Eternal 10.5, Cosmic 11, Supreme 12, Secret 13, Ascended 14, Primordial 15. Long ones (serpents, whales) are measured by length x 0.6.
- **Move / effect** = its own signature, about 1.5 to 2.5 s, now and then in the pen and at its reveal.

**Starborn, the rarity of event and limited pets (the owner, 29 December: "Make a seperate rating for event / limiteds thst dont have the same rarity as other pets", then "just have 1, and have like a higher tier like timeless and eternal but something more creative"):** all pets that are only sold are Starborn, above every other rarity. It has a name, colours, a halo, a way its letters move and a moving background of its own (the hall of the stars: `PetsConfig.EventRarities`, `WORLDS.Starborn` in `TierScene`); its lawn mark, its show in the pen and its sounds are those of Ascended (`Like`). How strong each one is stands in its own row of `PetsConfig.Exclusives`: `Earn`, `Friend`, `Party`, `Snow`, and `Step` = the rung it has in a flight and on the airship. A reveal in the world of another rarity: `World` (Mammoth Divine, Leopard Sacred); the egg's six have theirs in `Cine/SetsEgg.luau`. `PetsConfig.Rarities` finds Starborn by name, loops do not see it, so nothing rolls one; a table keyed by rarity needs `PetsConfig.Likened(t)`. No card shows odds for a pet that is only sold. The Angel Capybara is the highest pet of the game: 400 percent of the best other pet, three times that in events, more than the Aurora Wyrm even beside it (300 x 1.25); gate0 checks that nothing passes it.

**Friendly by nature (the owner, 29 December; manatee and llama left the list on 30 December, they are bosses now: docs/BOSS_REVEALS.md):** both capybaras, otter, koala, red panda, sloth, dolphin, penguin, beaver, platypus, kangaroo, squirrel, hedgehog, axolotl, seal and giraffe have kind faces: round eyes, no fangs, no tusks, a small smile. They stay large and strong. Where a row below gives one of them tusks or fangs, this line wins.

## 1 Breeze Valley
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| SkyChick | Common | raptor | terror-bird hatchling: hooked beak, crest of three sky feathers, long clawed legs, stub wings held out | stamps and screeches / ring of wind and gold down |
| CloverLadybug | Common | insect | a ladybird, broad and round: one red dome with seven black spots, black head with white cheeks, six legs, the clover on its horn (29 December; before: war beetle in armour) | opens its shields and hovers / green clover sparks |
| WindBunny | Uncommon | brute | jackalope of the storm: long antlers, ears swept back like blades, huge hind legs, crouched to leap | leaps on the spot / whirl of wind under its paws |
| CloudPuppy | Rare | dog | cloud mastiff: heavy neck, mane and tail of block clouds, brow over blue eyes, one paw forward | howls / small thunder clouds roll out of its mane |
| GoldenRobin | Epic | bird | golden war-hawk: breastplate of molten feathers, long tail blades, wings half open | spins upright with wings shut / burst of gold blades |
| BalloonPiglet | Legendary | heavy | sky boar with tusks, a back crest of sail fins and rising balloon sacs along its spine that lift it off the ground | inhales, floats up and slams down / blue shock ring |
| SunrisePeacock | Legendary | raptor | sun basilisk-peacock: crown, long snake neck, a fan of spear feathers with burning eyes | fans its tail / rays from every eye |
| ZephyrDragonfly | Mythic | insect | dragonfly drake: dragon head and claws, long segmented tail with a stinger blade, four glass wings | darts left and right / green after-images |

## 2 Rainbow Cloudlands
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| CloudSlime | Uncommon | brute | slime ogre: a heavy half-clear body with thick arms, a jaw full of candy crystals, a crown of cloud | slams both fists, wobbles / pink splash blocks |
| GumdropFrog | Uncommon | lizard | horned toad warrior: spiked back of sugar crystals, wide jaw, throat sac | puffs its throat and croaks / rings of colour |
| PrismFox | Rare | dog | crystal fox: lean and low, mane and tail of prism shards, slit eyes | shakes its shards / light breaks into seven beams |
| SkyUnicorn | Rare | hoof | war unicorn: armoured brow, long spiral lance horn, feathered hooves, mane like a flame | rears up / the horn draws a bow of light |
| SherbetMacaw | Epic | bird | thunder macaw: huge hooked beak, banded wings like flags, long tail streamers | loops its wings forward in a clap / three-coloured gust |
| RainbowPegasus | Legendary | hoof | pegasus stallion in gold bridle armour, six-banded wings wider than it is long | beats its wings standing / a rainbow under its hooves |
| KaleidoChameleon | Mythic | lizard | three-horned chameleon dragon on a high back sail, eyes in turrets, tail like a spring | shoots its tongue, changes colour from head to tail / kaleidoscope tiles |
| SpectrumGlider | Sacred | wyvern | manta-winged sky serpent: broad skins with light bands, two long whip tails, crown of fins | banks in the air / a wave of the spectrum runs over its wings |

## 3 Thunder Spire
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| StaticHedgehog | Rare | heavy | spine-back brute: a wall of charged quills, low skull, digging claws | bristles / arcs jump from quill to quill |
| CoilSnail | Rare | shell | siege snail: copper coil shell like a tower, armoured head with four horns | draws in, the coil spins / blue sparks climb the shell |
| SparkWolf | Epic | dog | storm wolf: jagged mane, scarred muzzle, bolt-shaped tail, stalking | howls / lightning runs down its back into the ground |
| ThunderOwl | Epic | bird | thunder horn-owl: brow horns like bolts, glaring gold eyes, hooked talons, cloak wings | turns its head round, spreads wings / a thunder ring |
| LightningGriffin | Legendary | drake | griffin: eagle front with crest, lion rear with claws, wings of blade feathers | rears and strikes / a claw of lightning |
| TempestRhino | Mythic | heavy | storm rhino: three horns, plates like thunder heads, glowing seams | scrapes, charges a step / dust and bolts from its horn |
| StormDragon | Sacred | drake | storm dragon: silver horns, chest plates, ragged wings, spiked tail | breathes / a beam of storm light and sparks |
| TeslaEel | Divine | serpent | electric leviathan eel: coiled high, jaw of needles, ring coils round its body | swims a figure of eight / arcs between its rings |

## 4 Starlight Orbit
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| RadarBat | Epic | wyvern | sonar bat fiend: giant dish ears, hooked wing claws, fangs | screams / rings of sound |
| CometTadpole | Epic | fish | comet eater: a round skull with a huge toothy jaw, a burning tail of ice blades | snaps and dashes / comet trail |
| OrbitDrone | Legendary | mech | hunter drone: one eye, four blade arms on an orbit ring, thrusters | the ring unfolds, scans / a cone of cyan light |
| StarHamster | Legendary | brute | space bruiser: broad-toothed badger-like beast in a cracked astronaut's armour, rocket pack, huge fists | fires its jets, pounds its chest / star exhaust |
| MechaDog | Mythic | mech | war hound of steel: open chest core, plated jaw, blade tail, missile pods | plates open and close / core flares, steam |
| PlanetOtter | Mythic | dog | ringed river beast: long armoured body with a planet's ring round its chest, sabre teeth | swims on its back, spins its ring / orbiting stones |
| AstroCat | Sacred | cat | void panther with a star field in its fur, floating armour collar, two tails | pounces into slow motion / stars freeze round it |
| VoyagerAlbatross | Divine | bird | solar albatross: vast wings of gold panels, probe-like beak, antenna crest | unfolds wing after wing / panels catch the sun |

## 5 Lunar Crater
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| DustArmadillo | Epic | shell | crater crusher: ball-shaped plates with craters and spikes, digging claws | rolls up and drops / ring of moon dust |
| SlumberKoala | Epic | brute | dream ogre: broad shoulders, heavy claws, half-shut glowing eyes, moon horns | yawns, swings its arms / drifting dream moons |
| AlienJelly | Legendary | kraken | brain jelly: armoured dome with three eyes, blade-edged tentacles | pulses upward / rings of acid-green light |
| LunaMoth | Legendary | insect | moon moth queen: fur collar, comb antlers, wings with staring eye marks and long tails | opens her wings / the marks glow, silver dust |
| MoonRabbit | Mythic | brute | moon warrior hare: tall, armoured, long ears like swords, a mortar hammer as its fist | hammer blow / a crescent wave |
| CraterGolem | Sacred | brute | golem of floating moon rock round a blue core, giant hands | throws its arms wide, the rocks circle / core beam |
| LunarWolf | Divine | dog | moon fenrir: silver mane, crescent horn over its head, violet star signs | howls / a full moon rises behind it |
| SeleneSwan | Celestial | bird | swan queen dragon: long armoured neck, crown, four wings | bows and spreads all four / a lake of moonlight |

## 6 Zodiac Nebula
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| TwinkleSeahorse | Legendary | serpent | sea-dragon knight: horned horse skull, plated S-shaped body, fin wings | thrusts its head like a lance / star bubbles |
| DipperPelican | Legendary | bird | maw pelican: a throat like a cave full of stars, spiked jaw | opens its beak wide / stars pour out |
| NovaCaterpillar | Mythic | insect | nova worm: armoured segments each with a burning heart, horned head, reared up | its hearts light one after another / a small nova |
| MeteorManta | Mythic | fish | meteor ray: rock-crusted wings, glowing cracks, whip tail with a stone | dives and pulls up / burning stones rain |
| GalaxyShark | Sacred | fish | galaxy megalodon: scarred, rows of teeth, neon fins, star skin | bites the air / a vortex in its jaws |
| CosmicLion | Sacred | cat | celestial lion: star mane that stands high over the forehead, gold markings, a crown that hovers over it, prowling and roaring | roars / the mane flares, constellations fly |
| StarlightPhoenix | Divine | bird | phoenix: spread wings of layered flame blades, long tail plumes, crest | folds up and bursts open / rebirth fire in pink and gold |
| NebulaDragon | Celestial | drake | nebula dragon: crown of horns, wings with a nebula in the skin, long neck and tail | rears with open wings / nebula breath |

## 7 Mars Magma Core
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| CinderSalamander | Legendary | lizard | fire salamander: black hide with burning patches, frill of flames, wide jaw | whips round / a circle of fire |
| AshVulture | Legendary | raptor | ash condor: bare horned skull, ragged ash wings, ember collar | mantles its wings / ash and embers |
| BlazePanda | Mythic | heavy | flame bear: black and red armour of fur, burning fists and brow | stands up and roars / its fists burst into flame |
| DuneCamel | Mythic | hoof | siege camel: two volcano humps, tusked face, stone plates | stamps / the humps erupt |
| MagmaHound | Sacred | dog | hell hound: basalt plates over magma, burning maw, chain-like spine | barks fire / cracks spread on the ground |
| LavaTortoise | Divine | shell | volcano tortoise: a mountain with a crater on its back, tusks, tree-trunk legs | rears its head / lava fountain |
| PlasmaRex | Celestial | saur | tyrant of plasma: giant jaw, glowing throat, spines like flames | roars / plasma beam to the sky |
| EmberWyrm | Eternal | drake | black fire dragon: burning wing skins, horn crown, molten belly | wraps itself in its wings, throws them open / storm of embers |

## 8 Saturnian Ice Rings
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| RingletSeal | Mythic | fish | tusked ring walrus: gold rings round its neck and tusks of ice, heavy shoulders | slams its tusks / ice spikes grow |
| HollyCardinal | Mythic | bird | frost cardinal: crest like a halberd, wings edged with ice thorns | dashes in a cross / red and white shards |
| GlacierOx | Sacred | hoof | glacier yak: horns like glaciers, fur of icicles, snorting | ploughs the ground / wall of ice |
| IcefallKoi | Sacred | serpent | dragon koi: whiskers, horns, long veil fins, half dragon already | leaps in an arc / a frozen waterfall |
| SnowPenguin | Divine | brute | emperor warlord: broad, armoured belly plate, ice crown, wing blades | crosses its wings and opens them / blizzard ring |
| FrostYeti | Divine | brute | yeti: huge arms, horned blue face, ice on its shoulders | beats its chest / avalanche of blocks |
| CrystalWhale | Celestial | whale | crystal leviathan: crystals along its back, tusked jaw, wide fins | breaches / a fountain of crystals |
| AuroraStag | Eternal | hoof | aurora stag king: antlers like a forest of light, cloak of frost | bows its antlers / northern lights hang between them |

## 9 Cyber Mothership
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| HoverBot | Mythic | mech | war bot: floating torso, visor, two cannon arms, shoulder blades | transforms its arms / green salvo |
| NeonAxolotl | Mythic | lizard | neon axolotl hydra-thing: branching gill horns, bright bands, webbed claws, long tail | gills flare / neon wave over its back |
| CyberAlien | Sacred | brute | alien overlord: long skull, four arms, energy blades, armour | draws its blades / a shield dome |
| LaserPanther | Sacred | cat | stealth panther: matt black plates, laser seams, blade tail | flickers out and strikes / three laser cuts |
| CircuitCobra | Divine | serpent | circuit cobra: hood of glowing boards, reared up, fangs | spreads the hood / current runs to its fangs |
| PhotonMantis | Celestial | insect | photon mantis: scythes of light, spiked collar, long wings | two cuts crosswise / the cuts stay in the air |
| BeamCow | Eternal | hoof | minotaur-bull of the saucers: horned, half machine, a beam ring round its neck | the ring lifts it / a tractor beam |
| SaucerSquid | Cosmic | kraken | mothership kraken: saucer crown, blade tentacles, one great eye | its arms open like a flower / beams from every arm |

## 10 Event Horizon
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| LureAngler | Sacred | fish | abyss angler: jaw like a gate, lure like a star, spines | the lure goes dark, then it bites / a flash in the dark |
| GravitonHippo | Sacred | heavy | gravity hippo: huge tusked maw, floating stone plates | opens its maw / stones rise and drop |
| VortexOctopus | Divine | kraken | vortex kraken: horned mantle, arms in a spiral, whirl in its middle | spins / a vortex under it |
| SingularitySerpent | Divine | serpent | world serpent round a small black hole, gold and black bands | bites its tail / ring of light |
| UmbraRaven | Celestial | raptor | three-eyed raven lord: cloak of shadow feathers, gold beak and claws | melts and rises again / black feathers with violet edges |
| QuasarPangolin | Celestial | shell | quasar pangolin: scales like blades with light under them, long claws | rolls into a ball / light bursts out of the poles |
| SpiralNautilus | Eternal | shell | nautilus titan: spiral shell like a galaxy, many hooked arms, armoured hood | draws in and shoots back / the spiral turns |
| VoidKitsune | Cosmic | dog | nine-tailed void fox: mask-like face, nine tails with violet flames | fans all nine tails / nine foxfires circle |

## 11 Mount Olympus
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| AmbrosiaBee | Sacred | insect | hive empress: crown, honeycomb armour, lance sting | salutes with her lance / golden honeycombs |
| HeraldRooster | Sacred | raptor | cockatrice: rooster head with a flame comb, dragon tail and wings | crows / sunrise rays |
| HalcyonKingfisher | Divine | bird | halcyon spear-bird: beak like a spear, wings like waves | dives beak first / a splash that turns to calm rings |
| HerculesBeetle | Divine | insect | Hercules beetle: giant double horn, gold and black plates; the lion skin on it has shut eyes, the beetle below is its only face | lifts its horn / a pillar of dust and light |
| HopliteBoar | Celestial | heavy | Calydonian boar: hoplite armour, crest, bronze tusks | lowers its tusks behind a shield plate / spears of light |
| ZeusEagle | Eternal | bird | eagle of Zeus: storm wings, laurel, a bolt in its talons | hurls the bolt / thunder |
| OracleDolphin | Cosmic | whale | oracle dolphin: leaps in a bow over its glowing orb, high round forehead, smile, golden bands, third eye (29 December; before: a horned sea-dragon) | circles an orb / visions in rings |
| MarbleCerberus | Supreme | dog | marble cerberus: three heads, cracks of blue fire, gold collars | the heads roar one after another / blue fire |

## 12 Astral Pantheon
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| PiscesTwins | Divine | fish | two dragon fish bound by a cord of light, circling each other | change places / a ring of water and stars |
| StarclawCrab | Divine | crab | fortress crab: one giant star-shaped claw, castle shell | clacks / a star shoots out |
| ScorpioScorpion | Celestial | spider | scorpion king: two tails, red heart star, pale mask with red eyes | strikes with both tails / red star venom light |
| TaurusBull | Celestial | hoof | astral bull: gold horns, constellation lines on dark flanks, muscles | tosses its head / the ground lights up |
| PolarisBear | Eternal | heavy | polar star bear: midnight fur, a star on its brow, ice armour | stands up under its star / the sky turns round it |
| CapricornSeagoat | Eternal | serpent | sea goat: horned goat front, dragon fish tail, waves for a mane | surges up / a wave carries it |
| AriesRam | Cosmic | hoof | golden ram: horns like galaxies, fleece of gold blocks | butts the air / a ring like a gong |
| ZenithGiraffe | Supreme | hoof | sky tower: giraffe-necked qilin with antlers and scales | lowers its head from the sky / stars fall along its neck |

## 13 Chrono Sanctum
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| ClockworkCuckoo | Divine | bird | clockwork roc: gears in its open breast, wings of clock hands | strikes the hour / rings of numbers without digits, only strokes |
| BygoneDodo | Divine | raptor | dread dodo: a giant ancient bird, axe beak, bone crest | pecks the ground / the ground ages and heals |
| PendulumAnkylo | Celestial | saur | ankylosaur: tail club as a pendulum, plates of brass | swings its club / each swing leaves an arc |
| DialTriceratops | Celestial | saur | triceratops: frill as a sundial, three glowing horns | turns its frill / a shadow sweeps round |
| SabreCub | Eternal | cat | sabre-tooth elder: huge fangs of amber, scars, heavy front | leaps / amber splinters |
| MillenniumCrane | Eternal | bird | thousand-year crane: long blade beak, wings like folded screens | one slow dance step / paper cranes of light |
| ParadoxPtero | Cosmic | wyvern | pterosaur with two time-shifted shadows, blade crest | shows itself twice / its double flies apart |
| EpochMammoth | Supreme | heavy | war mammoth of time: hourglass armour, four gold tusks | tramples / sand rises instead of falls |
| RelicPlesio | Secret | whale | relic sea titan: long neck, coral ruins on its back, lit star signs | surfaces / a temple of water light |

## 14 World Tree
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| SapdropGecko | Celestial | lizard | amber gecko drake: dewlap of glowing sap, frilled tail, clinging claws | flicks its tail / drops of amber light |
| DewdropCapybara | Celestial | heavy | river titan: huge calm beast with mossy armour, tusks, a pool on its back | shakes / dew rains with a rainbow |
| FruitbeakToucan | Eternal | bird | jungle roc: beak like a carved battering ram, leaf wings | drums with its beak / fruit bursts of light |
| BlossomSloth | Eternal | brute | blossom giant: ground sloth with arm-long claws, flowering back | stretches up / the flowers open |
| SunfurMonkey | Cosmic | brute | sun ape king: mane of rays, bracers, gold staff tail | leaps and lands on one fist / sun disc |
| LanternFirefly | Cosmic | insect | lantern warden: beetle knight with a great lantern abdomen, blade wings | raises its lantern / a hundred lights |
| LeafsailAnt | Supreme | insect | leaf-sail warlord: giant ant with leaf banners, spear jaws | plants its banners / shadows of an army |
| CrownQuetzal | Supreme | serpent | quetzalcoatl: feathered serpent, crown, long green tail | spirals upward / feathers of light |
| RunetailSquirrel | Secret | dog | Ratatoskr: a wild runner beast with a tail as large as a tree, star signs, horns | whirls its tail / star signs fly and burn in |

## 15 Starsea Lagoon
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| BubblePuffer | Celestial | fish | mine puffer: armoured ball with spikes, angry jaw | blows up / spikes of light |
| TidepoolPlatypus | Celestial | lizard | platypus drake: broad blade bill, venom spurs, armoured beaver tail | slaps its tail / a wall of water |
| DeepjawCroc | Eternal | lizard | abyss crocodile: endless jaw, ridge of glowing scutes | death roll / whirlpool |
| LanceSwordfish | Eternal | fish | lance fish knight: sword longer than itself, sail like a banner | thrusts / a line of light |
| CoralFlamingo | Cosmic | raptor | coral phoenix-crane: coral antlers, long legs, fan wings | one-legged turn / coral grows and fades |
| WishingStarfish | Cosmic | crab | star colossus: five armoured arms standing like a giant, one great eye and a mouth in its breast | spins like a wheel / a wish star rises |
| HarlequinShrimp | Supreme | crab | mantis-shrimp champion: hammer fists, plated in bright colours | punches / a bubble flash |
| SunrayLionfish | Secret | fish | sun lionfish: a crown of long rays, veil fins, striped face | spreads its rays / a sun behind it |
| SirenManatee | Ascended | whale | the mother of the tides, a boss: shoulders of old reef, crown of a conch, eyes of plain light, flippers like gates | sings / waves of light in rings |

## 16 First Light
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| DaybreakSunfish | Eternal | fish | daybreak disc: a giant sun-disc fish with blade fins and a mask | turns its face to you / dawn spreads |
| EarthdiverBeaver | Eternal | heavy | earth shaper: giant beaver with stone tail and tusks, an island on its back | slams its tail / land rises |
| LoomSpider | Cosmic | spider | fate weaver: tall spider with eight blade legs, gold threads, crown of eyes | plucks its threads / a constellation is woven |
| NectarHummingbird | Cosmic | bird | jewel duelist: rapier beak, blade wings, tiny head and a huge light tail | fences in the air / flower-shaped cuts |
| DawnFalcon | Supreme | bird | dawn falcon: gold mask, striped hood, sun disc, enamel feathers that fan out from a golden beam | folds and opens its wings / sunrise beam |
| StarhopKangaroo | Supreme | brute | star boxer: titan kangaroo with comet gloves, armoured tail | three punches / stars burst |
| SunbaskIguana | Secret | lizard | sun iguana dragon: sail of solar spines, crown, heavy tail | its spines charge one after another / solar flare |
| RadiantLlama | Ascended | hoof | a colossus of rose-red temple stone, a boss: neck like a tower of steps, mane of rays, the golden gate between its ears | steps onto the air / paths of light |
| SunScarab | Primordial | insect | a beetle as a walking fortress, a boss: black glass plates over fire, the half black sun on its head, two horns hold the burning ball | lifts the sun over its head / the first dawn |

## Sold and event creatures
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| AngelCapybara | Starborn | heavy | a colossal calm guardian, a boss with a kind face: white marble and gold, six wings, mane of cloud, a wide halo | opens its wings / halo light and feathers |
| FrostMammoth | Starborn | heavy | frost mammoth: ice tusks, fur of icicles, wings of frost | trumpets / snow storm |
| SnowLeopard | Starborn | cat | snow leopard spirit: long tail, frost armour, wings of ice | prowls and leaps / paw prints of frost |

## Winter egg (docs/WINTER_EGG.md)
| Id | Rarity | Plan | Creature | Move / effect |
|---|---|---|---|---|
| RimeWolf | Starborn | dog | frost wolf with a mane of icicles, blue breath, a scarred brow | howls / ice needles rise round it |
| SnowOwlKnight | Starborn | bird | armoured snow owl, wings like shields of ice, spear beak | mantles, throws its wings open / ring of snow |
| KrampusRam | Starborn | brute | horned winter ram on two legs, chains of ice, a bell on its belt | swings its chain / bells of blue fire |
| FrozenHydra | Starborn | saur | three-headed ice hydra, cracked panes from deep blue to white | the heads breathe one after another / three frost beams |
| BlizzardTitan | Starborn | brute | giant of glacier blocks floating round a storm heart | lifts both arms, a storm turns round it / blizzard |
| AuroraWyrm | Starborn | serpent | a serpent of dark clear ice, a boss: a tower of plates with the northern light down its belly, crown of five blades of ice | spirals up / the aurora fills the sky |
