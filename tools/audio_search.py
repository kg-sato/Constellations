"""Coordinator only: search the Creator Store (Studio MCP search_asset) for every AudioConfig key and keep candidates from
licence-safe creators only (Roblox's own library, Pro Sound Effects, APM and DistroKid partner music). Writes assets/audio/candidates.json.
    python tools/audio_search.py [Key ...]      (with keys: search only those and keep the rest of the file; "film" = every film key)"""
import concurrent.futures, json, math, pathlib, queue, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sound_measure  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "audio" / "candidates.json"
TRUSTED = {"Roblox", "ProSoundEffects", "APMOfficial", "DistrokidOfficial"}  # licensed partner libraries + Roblox
# key: (max seconds, [queries])
WANT = {
    "UIClick": (1, ["ui click", "button click", "pop click"]),
    "UIOpen": (1.5, ["ui open", "menu open swoosh", "pop up"]),
    "UIClose": (1.5, ["ui close", "menu close"]),
    "UIError": (1.5, ["ui error", "negative buzz", "denied"]),
    "Purchase": (2.5, ["purchase", "cash register", "coins reward"]),
    "CoinGain": (1.5, ["coin", "coin pickup", "collect coin"]),
    "Notify": (2, ["notification", "alert chime", "ding"]),
    "TimingTick": (0.6, ["tick", "clock tick", "click short"]),
    "TimingPerfect": (2, ["success chime", "perfect", "magic sparkle"]),
    "TimingGood": (1.5, ["positive blip", "success short"]),
    "TimingMiss": (1.5, ["fail", "negative", "wrong"]),
    "LaunchThump": (2, ["impact thump", "boom low", "cannon"]),
    "LaunchWhoosh": (3, ["whoosh", "swoosh fast", "rocket launch"]),
    "WindLoop": (30, ["wind loop", "wind", "air rushing"]),
    "RingChime": (2, ["chime", "bell ring", "magic chime"]),
    "RingBody": (1.5, ["whoosh short", "air pass"]),
    "PickupChime": (2, ["sparkle", "magic pickup", "twinkle"]),
    "PickupBody": (1.5, ["pickup", "collect"]),
    "CloudHit": (2, ["thunder hit", "electric zap", "impact"]),
    "CloudShatter": (2.5, ["shatter", "glass break", "puff"]),
    "StaminaSputter": (2.5, ["sputter", "engine sputter", "power down"]),
    "GateShatter": (3, ["glass shatter", "crystal break", "shatter"]),
    "DiveWhoosh": (3, ["dive whoosh", "falling whoosh", "whoosh down"]),
    "LandingBoom": (3, ["ground impact", "explosion low", "boom"]),
    "LandingChime": (3, ["magic shimmer", "chime", "sparkle"]),
    "RevealPop": (1.5, ["pop", "bubble pop", "cartoon pop"]),
    "RevealLegendary": (5, ["fanfare", "magic reveal", "angelic"]),
    "RevealMythic": (6, ["dark magic", "mystic reveal", "power up"]),
    "RevealSecret": (8, ["epic reveal", "cosmic", "riser"]),
    "EggCrack": (2, ["egg crack", "crack", "shell break"]),
    "GlassClink": (2, ["clink", "glass clink", "metal ting"]),
    "PowerUp": (3, ["power up", "charge up", "energy"]),
    "EventStart": (4, ["horn", "fanfare short", "event alert"]),
    "MusicHub": (240, ["happy upbeat", "cheerful", "adventure"]),
    "MusicFlight": (240, ["energetic", "uplifting", "action upbeat"]),
    "AmbienceHub": (60, ["birds ambience", "meadow ambience", "outdoor ambience"]),
    # Day 10: wing beats and the fall / wake-up cutscene
    "WingFlap": (0.9, ["wing flap", "bird wing flap", "feather whoosh", "cloth whoosh short", "flag flap"]),
    "WingFlapBig": (1.3, ["large wing flap", "dragon wing flap", "heavy whoosh", "cape whoosh"]),
    "WingJet": (0.9, ["thruster burst", "air burst short", "jet puff", "steam burst short"]),
    "WingCrystal": (1.3, ["crystal chime", "glass shimmer", "magic twinkle short", "glass ting"]),
    "FallWind": (25, ["wind rushing loop", "falling wind", "air rush loop", "skydiving wind"]),
    "Heartbeat": (1.8, ["heartbeat single", "heart beat", "heartbeat slow"]),
    "BreathIn": (2.0, ["gasp", "breath in", "inhale", "wake up gasp"]),
    "BodyThud": (1.0, ["body fall soft", "soft thud", "cloth impact", "pillow thud"]),
    "WakeChime": (2.8, ["soft shimmer", "dream chime", "rising sparkle", "magic wake"]),
    "PetGreet": (2, ["bird chirp single", "creature chirp cute", "squeak toy", "puppy whimper", "small animal squeak", "cartoon creature voice"]),
    "FootSoft": (1, ["footstep", "foot grass", "footsteps dirt single", "paw"]),
    # 2026-12-21: the storm monster and the pet reveal (storyboards v4-01 to v4-03)
    "MonsterRoar": (4, ["monster roar", "creature roar", "dragon roar", "beast growl", "demon roar"]),
    "MonsterLaugh": (3.5, ["evil laugh", "monster laugh", "creature laugh", "villain laugh", "deep laugh"]),
    "MonsterGulp": (1.5, ["gulp", "cartoon gulp", "swallow", "creature swallow", "slurp"]),
    "KnockHollow": (1.2, ["knock single", "wood knock", "hollow thump", "door knock heavy", "low drum hit"]),
    "DrumRoll": (6, ["drum roll", "timpani roll", "snare roll", "tom roll crescendo"]),
    "Whack": (1.5, ["cartoon whack", "heavy punch", "whack impact", "body punch", "big hit"]),
}

# 2026-12-21: the films' keys (docs/FILM_PLAN.md section 4). key: (max seconds, [queries], min seconds). A layered sound needs
# several takes, so more of them are kept, and their samples are read and measured with tools/sound_measure.py.
FILM = {
    "BedStorm": (180, ["storm wind ambience", "thunderstorm distant thunder", "howling storm wind", "hurricane wind", "rain thunder ambience", "stormy weather heavy wind"], 14),
    "BedSky": (180, ["high altitude wind", "soft wind ambience", "mountain wind", "gentle wind breeze", "wind open field", "wind airy light"], 14),
    "BedForge": (180, ["furnace roar", "forge ambience", "blast furnace", "volcano lava rumble", "industrial furnace fire", "steel mill ambience", "large fire roar"], 10),
    "BedTemple": (180, ["temple ambience", "cathedral room tone", "large hall air tone", "ethereal drone", "cave ambience", "heavenly pad", "angelic drone"], 10),
    "BedVoid": (180, ["space drone", "void ambience", "deep drone", "dark drone", "deep space ambience", "low rumble drone", "eerie drone"], 10),
    "RainLoop": (180, ["heavy rain", "rain steady", "rain loop", "rain on ground", "rain downpour"], 10),
    "EmbersLoop": (180, ["fire crackling", "campfire crackle", "fireplace fire", "bonfire", "embers crackle"], 8),
    "RiserShort": (3.5, ["riser", "short riser", "whoosh build up", "uplifter", "transition riser", "rising sweep", "reverse riser"]),
    "RiserLong": (12, ["riser", "tension riser", "cinematic riser", "trailer riser", "build up tension", "ascending build", "uplifter", "rising synth"], 3),
    "RiserReverse": (8, ["reverse cymbal", "reverse swell", "reversed whoosh", "reverse impact", "suck in reverse", "backwards cymbal"]),
    "HitSub": (8, ["sub drop", "sub boom", "sub hit", "bass drop", "low boom", "boomer", "deep impact low frequency"]),
    "HitBoom": (9, ["cinematic boom", "trailer hit", "big boom", "explosion impact", "huge impact", "epic hit", "cannon boom", "massive explosion"]),
    "HitBraam": (12, ["braam", "trailer horn", "cinematic brass hit", "horn blast low", "brass stab epic", "low brass impact", "scorched braam"]),
    "HitMetal": (9, ["anvil", "giant metal hit", "metal impact huge", "gong hit", "hammer anvil", "large metal impact reverberant", "metal slam echo", "iron door slam"]),
    "HitGlass": (7, ["glass shatter large", "ice crack", "glass break big", "window smash", "ice breaking", "glacier ice cracking", "sheet glass crash"]),
    "HitThunder1": (12, ["thunder crack", "lightning strike", "thunder clap close", "thunder strike"]),
    "HitThunder2": (14, ["thunder boom", "thunder roll", "thunder rumble long", "thunder heavy"]),
    "HitCrater": (9, ["meteor impact", "ground impact debris", "explosion debris dirt", "rock impact huge", "earth impact", "boulder crash", "explosion rubble"]),
    "HitMagic": (7, ["magic impact", "magic explosion", "spell cast", "magic burst", "energy impact", "power blast magic", "magic hit"]),
    "WhooshFast": (2, ["fast whoosh", "whoosh short", "swish fast", "swoosh quick", "whoosh by fast"]),
    "WhooshBig": (5, ["big whoosh", "large whoosh", "cinematic whoosh", "huge pass by", "whoosh massive", "epic whoosh"]),
    "WhooshLow": (5, ["low whoosh", "deep whoosh", "heavy whoosh", "bass whoosh", "rumble whoosh"]),
    "WhooshBy": (5, ["whoosh by", "pass by whoosh", "flyby", "jet pass by", "doppler pass", "whoosh past"]),
    "WhipPan": (1.5, ["whip whoosh", "whip pan", "fast swish", "swoosh transition", "arrow swish", "bamboo swish"]),
    "MonsterGrowl": (8, ["monster growl", "beast growl low", "lion growls pitched down", "creature growl", "dragon growl", "dinosaur growl", "giant creature"]),
    "MonsterRoar": (8, ["monster roar", "dragon roar", "dinosaur roar", "beast roar", "creature roar", "lion roar", "giant monster scream"]),
    "MonsterBreath": (8, ["monster breathing", "creature breath", "dragon breath", "beast breathing heavy", "large animal breath", "horse snort exhale", "alien breathing"]),
    "PetYelp": (4, ["coyote whimpering yelping", "small creature whinnying", "puppy yelp", "dog yelp", "puppy whimper", "small animal squeal", "fox yelp", "kitten cry", "animal startled squeak"]),
    "PetJoy": (5, ["guinea pig", "small creature whinnying", "puppy happy", "kitten meow cute", "puppy bark playful", "cute creature happy", "baby animal", "happy squeak", "bird chirp happy", "purr trill"]),
    "SpiritCall": (12, ["whale song", "ghostly animal call", "wolf howl", "loon call", "elk bugle", "ethereal creature", "whale call", "spirit voice"]),
    "FeatherFlutter": (4, ["bird wings flutter", "feather flutter", "pigeon wings", "wing flutter", "dove wings flapping", "birds take off"]),
    "WingUnfurl": (4, ["cloth unfurl", "sail unfurl", "parachute open", "flag whip", "dragon wings", "large wings flap", "tarp snap", "umbrella open"]),
    "WingSlam": (4, ["wing flap huge", "sail snap", "blanket snap", "heavy cloth slam", "canvas hit", "dragon wing flap", "giant wing"]),
    "ClothRush": (5, ["cloth flapping wind", "fabric movement fast", "cape whoosh", "jacket flapping wind", "flag flapping", "clothes flapping skydive"]),
    "RockDebris": (6, ["rock debris", "rubble falling", "stones falling", "rock slide", "dirt debris fall", "gravel falling", "brick debris"]),
    "ChainRattle": (4, ["chain rattle", "heavy chain", "chains drag", "anchor chain", "chain drop", "big chain movement"]),
    "MoltenPour": (8, ["lava", "molten metal", "lava bubble", "sizzle pour", "steam hiss sizzle", "hot metal water quench", "mud bubbling thick"]),
    "StoneRise": (8, ["stone slab drag", "stone scraping", "rock grinding", "stone door", "concrete slab drag", "tomb stone slide", "boulder rolling", "earthquake rumble"]),
    "RibbonUnwrap": (4, ["gift unwrap", "ribbon", "wrapping paper", "paper unwrap", "silk cloth pull", "tissue paper", "unwrapping present"]),
    "GiftFall": (6, ["falling whistle", "bomb fall whistle", "meteor falling", "incoming missile", "firework whistle", "descending whistle", "comet pass", "falling object whoosh"]),
    "CrowdPets": (12, ["guinea pig", "parakeet chirps", "puppies playing", "animals crowd", "birds chirping many", "kennel dogs", "kittens", "farm animals group", "zoo animals", "ducklings chicks peeping"]),
    "SparkleRise": (5, ["sparkle rise", "magic glissando", "ascending sparkle", "fairy dust", "magic ascending", "bell tree", "mark tree chimes", "wind chimes rise"]),
    "ChoirHit": (8, ["choir hit", "choir stab", "epic choir", "angelic choir", "choir ahh", "choir sting", "vocal choir impact"]),
    "ChoirSwell": (15, ["choir swell", "choir pad", "angelic voices", "heavenly choir", "choir crescendo", "choral", "voices ahh ethereal"]),
    "HarpGliss": (6, ["harp glissando", "harp gliss", "harp run", "harp sting", "harp up", "harp"]),
    "BellToll": (12, ["church bell toll", "bell toll", "large bell", "cathedral bell", "tubular bell", "big ben bell", "bell strike deep"]),
    "CrystalRing": (8, ["singing bowl", "wine glass ring", "crystal tone", "glass harmonica", "crystal bowl", "glass ring", "bell bowl ring"]),
    "TimeStop": (6, ["time stop", "slow down", "power down", "tape stop", "time freeze", "clock stop", "slow motion hit"]),
    "TimeResume": (6, ["rewind", "speed up", "power up whoosh", "tape start", "spin up", "fast forward", "time warp"]),
    "TornadoLoop": (120, ["tornado", "cyclone", "hurricane", "whirlwind", "vortex wind", "twister"], 6),
    "FireWings": (6, ["fire whoosh", "flame burst", "fireball", "flamethrower", "dragon fire", "fire ignite whoosh", "torch whoosh"]),
    "CueCalm": (240, ["peaceful orchestral", "calm sky", "gentle wonder underscore", "serene strings", "soft morning orchestral", "floating dream"], 15),
    "CueDread": (240, ["ominous tension", "dread orchestral", "dark cinematic tension", "sinister underscore", "approaching danger", "dark drone tension trailer"], 12),
    "CueChase": (240, ["epic chase", "action trailer", "orchestral chase", "adrenaline percussion", "hybrid action trailer", "escape orchestral action"], 15),
    "CueAftermath": (240, ["aftermath", "somber strings", "after the storm", "sad piano strings", "lonely emotional", "reflective orchestral"], 15),
    "CueForge": (240, ["epic drums percussion", "industrial epic", "anvil percussion", "taiko drums trailer", "war drums epic", "metal percussion trailer"], 15),
    "CueHero": (240, ["heroic fanfare", "epic hero theme", "triumphant orchestral", "superhero trailer", "victory orchestral", "heroic adventure"], 12),
    "CueWonder": (240, ["wonder orchestral", "magical orchestral", "sense of wonder", "discovery awe", "enchanted fantasy", "fairytale magic orchestral"], 15),
    "CueEpic": (240, ["epic orchestral trailer", "epic trailer choir", "epic build", "massive trailer", "cinematic epic rise"], 15),
    "CueLegendary": (240, ["majestic fanfare choir", "triumphant choir", "glorious orchestral", "olympus gods", "royal majestic epic", "legendary epic"], 12),
    "CueMythic": (240, ["dark epic choir", "dark fire epic", "apocalyptic choir trailer", "gothic choir orchestral", "demonic epic trailer"], 15),
    "CueSecret": (240, ["mysterious cosmic", "eerie otherworldly", "cosmic choir", "strange beautiful ambient", "mystery reveal", "ethereal space vocal"], 15),
    "CueFusion": (240, ["energy build hybrid", "rising electronic orchestral", "build and drop trailer", "power surge", "epic electronic trailer", "hybrid orchestral build"], 12),
    "CueGift": (240, ["whimsical magic orchestral", "playful magical", "christmas magic", "festive orchestral wonder", "surprise fanfare", "toy magic"], 12),
    "CueHome": (240, ["warm uplifting orchestral", "homecoming", "joyful orchestral", "happy ending", "heartwarming", "uplifting inspiring strings"], 12),
    # 2026-12-23: a film of its own for each pair of wings (docs/SET_FILMS.md section 6)
    "CueRainbow": (240, ["playful harp", "harp pizzicato strings happy", "light playful orchestral", "joyful harp strings", "whimsical adventure flute", "bouncy pizzicato", "fairytale ride", "running playful strings", "magical fun orchestral", "skipping cheerful orchestra"], 20),
    "CueThunder": (240, ["fast drums chase", "percussion action drums", "taiko fast tension", "urgent drums", "danger pursuit percussion", "battle drums orchestral", "storm action orchestral", "triumphant action trailer", "drum trailer intense", "tribal drums epic"], 20),
    "CueJets": (240, ["jet fighter", "aviation heroic", "punchy electronic rock", "countdown launch", "air force", "power rock trailer", "sports anthem", "launch sequence", "rocket launch music", "heroic synth rock", "big beat proud"], 20),
    "CueMoon": (240, ["glass ambient sparse", "moon", "lunar", "crystal ambient", "sparse piano space", "weightless", "celestial quiet swell", "slow warm swell", "zero gravity", "moonlight ambient"], 20),
    "CueStars": (240, ["celesta strings", "celesta magical", "starry night orchestral", "constellation", "stars wonder", "cosmos wonder orchestral", "music box strings build", "glockenspiel strings wonder", "universe majestic", "starlight"], 20),
    "CuePhoenix": (240, ["tender choir", "emotional strings choir soaring", "birth miracle orchestral", "soaring choir", "winter miracle", "tender piano builds epic", "flying emotional orchestral", "hope rising choir", "uplifting choir strings", "northern lights"], 20),
    "CueArcade": (240, ["chiptune", "8 bit", "8-bit game", "video game retro", "arcade", "synthwave", "retro game synth", "chiptune upbeat", "pixel", "retro wave neon", "game boy"], 20),
    "CueRavens": (240, ["dark music box", "creepy music box", "gothic strings dark", "haunting low strings", "sinister cello", "raven", "dark waltz", "haunted", "eerie strings hit", "dark fairytale", "crooked creepy waltz"], 20),
    "CueOlympus": (240, ["ceremonial brass choir", "coronation", "royal fanfare", "majestic brass", "imperial march choir", "regal procession", "throne room", "noble fanfare trumpets", "sacred choir brass", "ancient greece epic"], 20),
    "CueGlass": (240, ["frozen time", "shimmering ambient build", "glass shimmering strings", "suspended time", "ice crystal", "minimal pulsing strings bright", "arpeggio strings rushing", "time stands still", "ethereal to epic", "shimmering uplifting"], 20),
    "HarpNote": (6, ["harp note", "harp pluck single", "harp string pluck", "harp"]),
    "SurfRide": (20, ["water skiing", "surfing wave", "water slide", "snowboard ride", "ski slide snow", "water rushing fast", "surfboard", "boat wake", "jet ski", "ice skating glide"], 2),
    "WaterSplash": (4, ["water splash", "splash small", "splash dive", "body splash", "water slap", "foot splash", "puddle splash"]),
    "BoltStrike": (7, ["lightning bolt", "electric strike", "lightning strike crack", "electrical explosion", "high voltage spark", "electric zap big", "tesla coil discharge"]),
    "BoltHold": (30, ["electricity buzz", "electric arc", "tesla coil", "high voltage arc", "electrical current", "energy field buzz", "plasma", "force field"], 1),
    "ZapDash": (3, ["electric whoosh", "zap", "laser zap whoosh", "energy whoosh", "electricity burst short", "electric pass by", "teleport zap"]),
    "BedHangar": (180, ["hangar ambience", "airport tarmac", "aircraft carrier deck", "aircraft hangar", "industrial hum machinery ambience", "factory room tone", "generator hum", "jet engine idle distant", "ship deck wind"], 10),
    "RobotArm": (6, ["robot arm", "servo motor", "robotic movement", "hydraulic movement", "mechanical arm", "servo", "industrial robot", "robot motion"]),
    "ClampLock": (4, ["metal clamp", "lock clank", "metal latch", "mechanism lock", "clamp close", "heavy lock", "metal clunk", "mechanical lock in place", "airlock"]),
    "TurbineSpool": (30, ["turbine start", "jet engine start", "turbine spin up", "engine spool", "turbine whine", "jet start up", "helicopter turbine start", "turbine power up"], 1),
    "CountBeep": (3, ["countdown beep", "beep single", "race start beep", "electronic beep", "tone beep", "timer beep"]),
    "Afterburner": (20, ["afterburner", "jet take off", "rocket blast", "jet blast", "fighter jet take off", "thruster", "rocket engine burst", "jet engine roar"], 1),
    "SonicBoom": (9, ["sonic boom", "supersonic", "sound barrier", "jet boom", "shockwave", "air explosion", "blast wave"]),
    "BedMoon": (180, ["space hum", "low hum drone quiet", "lunar ambience", "spaceship hum", "calm drone", "sub drone soft", "asteroid ambience", "deep hum", "airy space tone"], 10),
    "MoonStep": (3, ["footstep sand soft", "footstep snow", "sand footstep single", "soft thud dust", "dirt thud", "body fall sand", "boot step dirt"]),
    "CrystalPing": (5, ["crystal ping", "glass ping", "glass tink", "crystal note", "glass bell", "chime single note", "triangle ping"]),
    "CrystalGrow": (10, ["crystal growing", "ice forming", "ice crackle", "freezing", "crystals", "glass creak", "frost", "crystal shimmer", "ice stretching"], 1),
    "BedStars": (180, ["starfield ambience", "cosmic shimmer", "twinkling ambience", "space ambience bright", "magical ambience", "shimmering pad", "fairy ambience", "nebula", "celestial pad"], 10),
    "StarPing": (5, ["celesta note", "glockenspiel note", "bell note single", "star twinkle", "toy piano note", "vibraphone note", "magic ding"]),
    "StarLine": (5, ["magic trail", "sparkle whoosh", "magic wand", "shooting star", "fairy dust whoosh", "comet whoosh", "light streak", "shimmer pass by"]),
    "BedIce": (180, ["ice cave", "cave ambience drips", "glacier ambience", "frozen wind", "arctic wind", "cave wind", "cavern", "ice creaking ambience"], 10),
    "IceCrack": (7, ["ice cracking", "ice crack", "frozen lake crack", "glacier crack", "ice creak", "ice stress", "shell crack large"]),
    "IceBurst": (8, ["ice shatter", "ice smash", "ice breaking large", "ice explosion", "glacier calving", "ice block smash", "icicles falling", "frozen shatter"]),
    "IceBreath": (5, ["cold breath", "freeze spray", "frost breath", "icy wind gust", "freezing blast", "cartoon sneeze", "animal sneeze", "cold air burst", "breath exhale"]),
    "PhoenixChirp": (4, ["chick chirp", "baby bird chirp", "chick peep", "bird squeak single", "duckling", "baby eagle", "hatchling", "bird chirp single"]),
    "PhoenixCry": (9, ["eagle cry", "hawk screech", "eagle scream", "phoenix", "falcon call", "bird of prey", "giant bird", "red tailed hawk", "peacock call"]),
    "BedArcade": (180, ["neon city ambience", "cyberpunk city", "video arcade", "electric hum city", "futuristic city", "neon sign buzz", "synth hum", "computer room", "digital ambience"], 10),
    "ArcadeJump": (2, ["8 bit jump", "video game jump", "retro jump", "game boing"]),
    "ArcadeCoin": (2, ["8 bit coin", "video game coin", "retro coin", "game pickup"]),
    "ArcadePower": (4, ["8 bit power up", "video game power up", "retro powerup", "game level up"]),
    "ArcadeCount": (2, ["score count", "8 bit blip", "video game blip", "digital tick", "retro blip"]),
    "ArcadeWin": (6, ["8 bit win", "video game win", "level complete", "victory jingle", "game success"]),
    "BedRavens": (180, ["dark forest ambience", "haunted forest", "eerie wind", "graveyard ambience", "creepy woods", "spooky night wind", "dark swamp", "tree creaking wind"], 10),
    "RavenCaw": (5, ["raven caw", "crow caw", "raven call", "crow single", "raven croak", "raven"]),
    "RavenFlock": (15, ["crows flock", "flock of crows", "ravens", "birds flock take off", "flock wings", "bats flock", "pigeons flock fly", "birds swarm"], 1),
    "EyeOpen": (5, ["eerie glint", "dark shimmer", "sinister sting short", "reverse bell", "dark magic", "metallic shing", "ominous hit short", "evil sparkle"]),
    "ShadowStep": (5, ["dark whoosh", "ghost whoosh", "shadow", "smoke poof", "teleport", "phantom pass by", "vanish", "disappear"]),
    "BedOlympus": (180, ["mountain top wind", "courtyard ambience birds", "ancient temple", "holy ambience", "monastery", "wind chimes distant", "summer evening birds", "mediterranean ambience"], 10),
    "TrumpetCall": (6, ["trumpet note", "trumpet single note", "bugle", "fanfare trumpet short", "horn call single", "herald trumpet", "brass note", "trumpet"]),
    "StoneTurn": (6, ["stone grind short", "stone scrape", "statue moving", "rock slide short", "stone mechanism", "concrete scrape", "heavy stone", "millstone"]),
    "SwordTouch": (6, ["sword ring", "sword draw", "sword shing", "blade ring", "metal ring soft", "sword unsheathe", "sword tap", "metal ting"]),
    "MarbleCrack": (5, ["stone crack", "rock crack", "marble crack", "ceramic crack", "concrete crack", "stone breaking", "plaster crack", "tile crack"]),
    "FireBowl": (6, ["fire ignite", "torch light", "gas ignite whoosh", "fire whoosh ignite", "flame ignition", "fire start", "bonfire ignite", "fire burst"]),
    "BedGlass": (180, ["glass drone", "glass harmonica", "shimmering drone", "crystal ambience", "singing bowl drone", "frozen ambience", "high ethereal drone", "bowed glass", "glass pad"], 10),
    "GlassCrash": (7, ["glass crash huge", "window smash large", "plate glass shatter", "glass explosion", "skylight crash", "massive glass", "glass shatter"]),
    "GlassStep": (4, ["glass tap", "glass clink", "glass set down", "glass plate", "glass knock", "wine glass tap", "glass thunk"]),
    "GlassGather": (9, ["reverse glass", "glass reversed", "glass shards moving", "glass debris", "glass tinkle", "glass pieces sweep", "chandelier", "broken glass swept"]),
    # 2026-12-25: the last four pairs (13 Sandglass, 14 World Tree, 15 Starsea, 16 First Light)
    "BedTomb": (180, ["desert wind", "tomb ambience", "sand wind", "crypt ambience", "stone chamber air", "large cavern air tone", "mine shaft ambience", "underground tunnel wind", "dungeon"], 10),
    "CueTomb": (240, ["egyptian adventure", "desert adventure orchestral", "ancient egypt epic", "arabian chase orchestral", "treasure hunt adventure", "tomb", "middle eastern action orchestral", "sneaking then chase orchestral", "pharaoh", "swashbuckling adventure", "archaeologist adventure", "clockwork orchestral", "cairo", "sahara", "arabian nights", "desert caravan", "middle east cinematic", "mummy", "ancient ruins", "explorer quest orchestral", "sphinx", "sultan", "persian epic", "temple adventure"], 20),
    "SandPour": (20, ["sand pour", "sand falling", "pouring sand", "sand dump", "gravel pour", "grain pouring", "sand trickle", "rice pour", "dirt pour"], 1),
    "CogTurn": (20, ["gears turning", "clock tower mechanism", "wooden mill gears", "giant gear", "windmill mechanism", "large clock winding", "drawbridge", "heavy winch crank", "ratchet large", "water wheel creak", "clock gears", "clock mechanism", "millstone", "mechanical gears", "wheel stone rolling", "machine gears turning", "winding mechanism", "rusty gears", "wooden wheel creak"], 1),
    "BedGrove": (180, ["night forest crickets", "crickets night ambience", "jungle night", "frogs pond night", "summer night insects", "rainforest night", "swamp night frogs", "tree frogs"], 10),
    "CueGrove": (240, ["joyful tribal drums", "forest dance", "hand drums uplifting", "playful percussion marimba", "world percussion dance", "celtic dance drums", "african drums joyful", "drums and flute dance", "body percussion claps playful", "jungle drums orchestral", "folk dance stomp clap", "120 bpm drums orchestral", "kalimba uplifting", "marimba uplifting", "playful tribal", "jungle adventure", "african celebration", "drum circle", "safari", "fairies dance", "elves", "wildlife playful", "nature uplifting percussion", "stomps claps uplifting"], 20),
    "MushroomDrum": (5, ["tom drum hit", "taiko hit single", "djembe hit", "hang drum note", "tongue drum", "low drum hit soft", "timpani hit single", "floor tom hit", "conga hit low", "udu drum", "marimba low note", "log drum", "taiko", "bass drum single hit", "kettle drum", "big drum", "drum hit deep", "steel drum note", "kalimba note", "bamboo tube hit", "tabla", "boomwhacker", "drum tuned", "log drum hit"]),
    "LightChirp": (3, ["cute chirp", "tiny creature chirp", "magic chirp", "fairy voice", "firefly", "small twinkle", "cute squeak", "little bird chirp single", "alien chirp cute", "cartoon chirp", "chirp", "tinkle short", "fairy", "pixie", "cartoon twinkle", "cute creature", "chick", "small bird"]),
    "LeafRush": (6, ["leaves rustle", "tree shake leaves", "leaves whoosh", "foliage movement", "bush rustle", "branch swish leaves", "leaves blowing gust", "palm fronds", "running through leaves"]),
    "BedLagoon": (180, ["water lapping boat", "gentle waves lapping", "calm lagoon", "tropical beach waves", "small waves shore", "dock water lapping", "seagulls gentle ocean", "lake lapping", "harbor water"], 10),
    "CueLagoon": (240, ["ukulele playful", "lazy island", "hawaiian", "steel drum calypso", "tropical orchestral fun", "comedy pizzicato adventure", "beach happy orchestra", "whistling ukulele", "fishing", "caribbean joyful", "comic orchestral chase", "summer holiday uplifting ukulele strings", "ukulele orchestra", "tropical paradise", "calypso", "steel pan", "island adventure", "marimba comedy", "pirate comedy", "sailing uplifting", "ocean adventure", "summer fun", "happy whistling", "mermaid"], 20),
    "RodCreak": (5, ["wood bend creak", "fishing rod", "bow stretch", "bamboo creak", "wood stress creak", "branch bend", "rope creak short", "archery draw", "wooden creak short"]),
    "LineRun": (12, ["fishing reel", "reel line out", "fishing reel spin", "fishing line", "zip line", "cable reel fast", "reel whir", "bicycle freewheel", "tape measure"], 1),
    "BubbleRise": (8, ["bubbles underwater", "bubbles rising", "scuba bubbles", "air bubbles burst", "water bubbles", "bubble stream", "blowing bubbles underwater", "diver exhale bubbles"]),
    "FishCall": (9, ["whale call", "whale moan", "whale song", "underwater creature", "friendly monster low", "humpback whale", "large animal moan", "manatee", "sea creature", "cow moo pitched", "walrus", "whale", "sea lion", "dinosaur", "creature moan friendly", "cartoon creature low", "giant creature vocal", "blue whale", "orca", "dolphin"]),
    "BedDawn": (180, ["night wind soft", "cold wind low", "plain wind night", "arctic wind", "quiet wind", "lonely wind", "tundra", "high plateau wind", "gentle wind night", "eerie calm wind"], 10),
    "CueDawn": (240, ["sunrise orchestral choir", "new dawn", "first light", "glorious choir orchestra crescendo", "epic uplifting choir", "creation genesis choir", "heaven opens choir", "hymn choir triumphant", "daybreak", "soaring choir climax", "awe inspiring choir build", "journey to the light", "sunrise", "dawn", "ethereal choir to epic", "miracle choir", "angels choir", "rebirth", "ascension", "eternal light", "lux aeterna", "triumph of light", "epic hope choir", "glory choir orchestra"], 20),
    "RopePull": (6, ["rope strain", "rope pull", "rope creak", "ship rope tension", "rope stretch", "heavy rope", "mooring line creak", "rope tighten", "tug of war", "rope creak ship", "rigging creak", "leather creak", "rope taut"]),
    # 2026-12-26: the playlists grow with the player (AudioConfig Chapter): two flight tracks for each chapter, and two more for the hub
    "MusicStars": (180, ["magical flight orchestral", "enchanted sky", "dreamy orchestral adventure", "APM galaxy wonder", "starlight orchestral", "twinkly orchestration fantasy adventure", "magical cinematic orchestra with harp celeste woodwinds", "sense of wonder cinematic orchestra fantasy film", "wonderland fairy tales magical orchestra harp", "sparkling celeste strings enchanting", "Magical Surprise", "Living in Wonderland", "fantasy film magical flying wonder orchestra", "awe wonder building orchestra glockenspiel", "enchanting family adventure film orchestra"], 90),
    "MusicSpace": (180, ["space adventure orchestral", "spaceship heroic", "hybrid orchestral adventure", "APM space hero", "APM voyage", "Protector Of The Sky", "adventurous optimistic building cinematic orchestra fantasy film", "valiant cinematic orchestra superhero movie adventure film", "uptempo inspiring hybrid orchestral brass strings drums", "space exploration cinematic orchestra soaring", "daring heroic quest orchestra driving strings", "galactic adventure film orchestra synth", "Infinite Possibility", "fast heroic cinematic orchestra science fiction film"], 90),
    "MusicMyth": (180, ["mythical harp choir", "APM olympus", "enchanted kingdom", "APM fairytale choir", "APM harp orchestral", "cinematic orchestra with choir harp fantasy film", "ancient legend choir orchestra majestic", "magnificent heroic cinematic orchestra strings choir", "harp choir strings ethereal uplifting", "ancient civilization epic orchestra choir hopeful", "noble kingdom orchestra choir", "angelic wordless choir orchestra harp magical", "lyre harp flute ancient greek", "majestic fantasy choir horns", "sacred light choir orchestra soaring"], 90),
    "MusicDawn": (180, ["triumphant orchestral uplifting", "APM new horizon", "APM triumph", "APM sunrise", "soaring orchestral", "APM majestic", "victorious epic building cinematic orchestra", "soaring hope fulfilment strings brass", "triumphant cinematic orchestra fast adventure film", "glorious passionate uplifting orchestra", "inspirational soaring strings horns choir victory", "optimistic sweeping orchestra celebration", "panoramic orchestral melodies soar", "Sound of Victory", "joyful triumphant finale orchestra", "Keys To Freedom", "Aerial Journey"], 90),
    "MusicHub3": (180, ["playful pizzicato", "pizzicato piano happy", "light harp flute playful", "APM curious", "APM garden", "APM sunny day", "sprightly pizzicato strings piano gentle harp", "peppy plucked strings warm piano quirky", "light happy flute harp strings", "delicate playful harp glockenspiel woodwind", "whimsical cheerful orchestra pizzicato flute", "Wishing Well Footprints", "charming light-hearted woodwind harp pizzicato", "gentle happy harp flute children", "Birds Eye View", "Playful, bustling harp and pizzicato strings"], 90),
}


def dur(desc):
    m = re.search(r"Duration:\s*([\d.]+)\s*seconds", desc or "")
    return float(m.group(1)) if m else None


def search(key, lives):
    """Every query of one key; returns its candidates"""
    mx, queries, *mn = {**WANT, **FILM}[key]
    seen, cands = set(), []
    # partner libraries name files descriptively ("... (SFX)"); APM/DistroKid tracks surface with "music"/"APM"
    extra = [] if key in FILM else [f"APM {q}" for q in queries] if mx > 60 else [f"{q} SFX" for q in queries]
    live = lives.get()
    for q in queries + extra:
        args = {"query": q, "assetType": "Audio", "audioMaxDuration": math.ceil(mx), "maxResults": 50 if key in FILM else 25}
        if mn:
            args["audioMinDuration"] = mn[0]
        try:
            r = json.loads(live.call("search_asset", args))
        except Exception as e:
            print(key, q, "search failed", e)
            continue
        for x in r.get("results", []):
            if x.get("creatorName") in TRUSTED and x.get("isFree") and x["assetId"] not in seen and (dur(x.get("description")) or 0) <= mx:
                seen.add(x["assetId"])
                cands.append({"id": x["assetId"], "name": x["name"], "creator": x["creatorName"], "duration": dur(x.get("description")),
                              "desc": (x.get("description") or "")[:160].replace("\n", " "), "query": q})
    lives.put(live)
    print(key, len(cands), flush=True)
    return cands if key in FILM else cands[:12]


def main():
    only = sys.argv[1:]
    res = json.loads(OUT.read_text(encoding="utf-8")) if only and OUT.exists() else {}
    keys = [k for k in {**WANT, **FILM} if not only or k in only or ("film" in only and k in FILM)]
    lives = queue.Queue()
    for _ in range(4):  # four searches at a time keep the run, and so the Studio lock, short
        lives.put(sound_measure.Live())
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for key, cands in zip(keys, pool.map(lambda k: search(k, lives), keys)):
            res[key] = cands
    while not lives.empty():
        lives.get().close()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
