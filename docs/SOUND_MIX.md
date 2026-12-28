# How the game's sound is mixed

The owner, 2026-12-27: "the sfx / background music i feel like for this game is way too loud. The rain in teh reveal section overpowers the music aswell as sfx, remove or really lower the volume of that. And there is alot of volume / sfx clutter in alot of the game sections".
Older rules that still hold: music never dims, ducks or stops for a sound; no sound is cut off; music fits wings, flying and mythology.
Nobody who worked on this can hear. Everything below is loudness and counting, not listening.

## What others do

Loudness targets (LUFS, closer to 0 is louder):

| Who | Target | How sure |
|---|---|---|
| Game Audio Network Guild | -16 for mobile, -24 for console, peaks under -1 dBTP on console | [their document](https://www.audiogang.org/wp-content/uploads/2015/04/IESD-Mix-Ref-Levels-v03.02.pdf), read |
| Sony, for its handheld | -18, give or take 2 | [article of 2013](https://designingsound.org/2013/02/loudness-in-game-audio/), second hand |
| Rob Bridgett, for children's games on headphones | about -28, up to -24 in a noisy place | [article](https://audiomediainternational.com/mobile-loudness-an-adaptive-approach/), one expert's opinion |
| Tim Reichert | "Err on the quiet side": a player turns a quiet game up more easily than a loud one down | [blog](https://tim-reichert.com/your-game-is-too-loud/), opinion |

- **Roblox** gives no loudness target that I found. Its pages say to put sounds in groups and set each group's volume ([sound groups](https://create.roblox.com/docs/sound/groups.md)); a Sound's Volume goes from 0 to 10 and starts at 0.5 ([Sound](https://create.roblox.com/docs/reference/engine/classes/Sound.md)).
- **Limiter**: `AudioLimiter` ([page](https://create.roblox.com/docs/reference/engine/classes/AudioLimiter.md)) works only with the newer wired audio objects, not with the Sounds and SoundGroups this game uses. For those there is `CompressorSoundEffect` ([page](https://create.roblox.com/docs/reference/engine/classes/CompressorSoundEffect.md)). **Sounds at once**: no official number from Roblox. Forum players name 50 to 300 ([one thread](https://devforum.roblox.com/t/new-audio-api-features-directional-audio-audiolimiter-and-more/3282100)).
- **Too many sounds**: Unreal has a most-at-once number, a rule for which sound gives way (one is "Prevent New") and a shortest time between two plays ([Unreal](https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide)). We do the same.
- **Casual games**: routine sounds light and short, big rewards get the room, not every small thing needs a sound ([Flutu](https://flutumusic.com/2023/12/19/casual-puzzle-game-sfx/), a studio's advice). Change the pitch of repeats ([Game Developer](https://www.gamedeveloper.com/audio/how-to-make-a-casual-mobile-game---designing-sounds-and-music), one developer).
- **Settings**: separate sliders for music, effects and ambience ([Xbox guideline 105](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/105)). We have all three. **Pet Simulator X and Steal a Brainrot** have a music switch and an effects switch, says a search summary of their fan wikis; the pages did not open. For Pet Simulator 99, Tap Simulator and Throw Food for Animals I found nothing about sound. **Grow a Garden**: a search summary says its rain drowns the music. So other games have that fault too.
- **The owner's own recordings** of six Roblox games: in five (Snipe for Baddies, Grow Wings, a tower defence, a mining game, a clicker) the loudest moment is 4 to 9 dB over the usual loudness, in a fishing game 16. How loud Roblox was set there is not known, so only the distance counts.

## What was wrong (measured before the change)

- **Rain**: on a phone's speaker (over 300 Hz) the rain of the rope reveal came out at -26.0 LUFS and its music at -31.7: the rain was 5.7 dB louder than the music. 93 % of the main rain recording lies over 2000 Hz, where it covers everything like a hiss.
- **Wind hiss** in films (`WindHiss`) was at -21.4, louder than the music's middle (-23).
- **Effects over the music**: 43 % of the time in the flight session, 62 % in a new player's reveal, 77 to 83 % in the takeoffs.
- **Fastest repeater**: the tick of a number that counts up in the reveal, 48 times in one second, one in every frame.
- **Pile-ups**: up to 9 different sounds heard at once in a reveal, and up to 99 recordings running at once. One knock on the cloud played up to seven sounds together.

## Our rules

All numbers are in `src/shared/AudioConfig.luau`: `Loudness` (one number for the whole game) and `Kinds` (one row for each kind of sound).

1. The music is the reference: its middle is heard at about -29 LUFS. `Loudness = 0` would bring back the old overall level.
2. Over the music's middle at most: big hits and prizes +4.5 dB, other effects +2.5, buttons and money +1, frequent small sounds +0.5, whooshes -2, loops and beds -4 at their loudest place.
3. One sound leads and one supports it. What would come on top within 0.3 s does not start (`Room`). A sound that has started is never cut for another.
4. Whooshes, wing beats and ticks are `Light`: they never keep an important sound from playing.
5. Pet voices and prize fanfares always play (`Star`).
6. The same small sound comes at most every 0.12 s, a whoosh every 0.3 s, a button every 0.07 s.
7. The limiter stays on the effects alone. On the whole mix it would press the music down under every hit, which the owner forbade.
8. No rain in the pets' reveals.

Check after every change: `python tools/film_mix.py levels`, `cuts` and `holes` (offline), `tools/audio_check.py` (in the game), `tools/sound_trace.py table <trace>` (the table below).

## Before and after

Recorded in the game with `sound_trace.py`, loudness in LUFS. "Over the music" = how much of the time the effects are louder than it. "At once" = different sounds heard together, on average / most.

| Section | Whole | Loudest moment | Over the music | At once |
|---|---|---|---|---|
| New player's opening film | -19.5 to -27.2 | -17.3 to -24.2 | 52 to 13 % | 1.9 / 5 to 1.0 / 3 |
| His first flight | -23.5 to -29.8 | -20.7 to -27.4 | 9 to 0 % | 0.8 / 3 to 0.5 / 2 |
| The fall and the landing | -19.3 to -27.3 | -16.3 to -23.7 | 57 to 11 % | 2.7 / 5 to 1.3 / 4 |
| The hub, on foot | -22.9 to -29.4 | -20.2 to -27.6 | 0 to 0 % | 0.3 / 1 to 0.2 / 1 |
| Windows | -22.9 to -28.8 | -20.5 to -26.4 | 0 to 0 % | 0.3 / 2 to 0.3 / 1 |
| Training | -22.1 to -28.6 | -19.6 to -26.7 | 0 to 0 % | 0.9 / 5 to 0.4 / 2 |
| A purchase popup | -20.9 to -28.8 | -19.0 to -26.4 | 57 to 39 % | 2.9 / 5 to 2.2 / 5 |
| Launch, the full film | -20.0 to -27.7 | -17.5 to -24.6 | 77 to 43 % | 2.5 / 5 to 1.3 / 3 |
| Flight | -20.4 to -28.1 | -17.1 to -26.2 | 44 to 6 % | 2.6 / 6 to 1.6 / 4 |
| The pick | -21.9 to -28.2 | -19.6 to -26.7 | 0 to 0 % | 1.0 / 4 to 0.4 / 2 |
| A short reveal | -18.9 to -26.4 | -16.3 to -23.2 | 51 to 28 % | 3.3 / 8 to 1.9 / 6 |
| The way home (2 s, new player) | -19.2 to -25.5 | -17.4 to -23.8 | 62 to 62 % | 2.3 / 5 to 1.8 / 5 |

### The last run, 28 December: every part of the game

"Over the music" as above. "Before" = the first recording of that day, where something was mended after it. With a dash: from the lowest to the highest of several.

| Section | Loudest moment | Over the music | Before | At once, most |
|---|---|---|---|---|
| Hub, windows, training | -25.8 | 0 to 1 % | | 3 |
| Popup of a purchase or an hourly chest | -25.8 | 0 to 13 % | | 4 |
| Launch, the full film (8 s) | -25.4 | 23 % | 42 % | 3 |
| Launch, the short films (2 to 4 s) | -25.8 | 20 to 38 % | 38 to 61 % | 4 |
| Flight | -25.6 | 0 to 36 %, most of it under 10 % | | 4 |
| A new horizon (3 s) | -25.4 | 42 to 53 % | 84 % | 4 |
| The fall and the landing | -23.8 | 8 to 22 % | | 4 |
| Short reveals | -23.0 | 26 to 31 % | 25 to 36 % | 7 |
| The way home, all three ways | -24.8 | 0 to 16 % | 0 to 44 % | 4 |
| Sandglass wing film | -22.9 | 9 to 10 % | | 5 |
| Winter Egg film, three eggs | -22.5 | 26 % | | 4 |
| The airship leaves and comes home; it has no sound of its own | -27.2 | 0 % | | 1 |
| Airship Unlocked banner | -23.8 | 12 % | | 4 |
| Daily window | -26.3 | 0 % | | 2 |
| Films of the Daily reward and the chests | -23.0 | 12 to 25 % | 30 to 49 % | 6 |

- Mended: `HitBoom` dies away over 2.6 s instead of 5.8 and is 2 dB softer; `PawStep`, `BalloonPop`, `TimeStop` and `TimeResume` are softer; fewer or softer hits at the landings of the takeoffs, the gift films and the ways home; the tick of the perfect launch is louder (it was buried); the hammer blow of the Magma Core film stands out again.
- Music: two tracks had soft places of their own, up to 8 dB, which a player hears as dimming. `MusicSpace1` starts after them now, `MusicMyth1` hands over before its one, and `film_mix.py holes` finds dips of 5 dB.
- Traces in `qa/sound`: `before_join`, `mix0_` (before), `mix1_`, `mix2_` (after), `last_` to `last4_` (28 December).
- Recordings running at once in a flight session: most 99 before, 39 now; 95 % of the time under 47, now under 27.
- Offline, loudest moment: ten reveals from -15.1 to -17.0 down to -22.5 to -23.9; the films of the forge, the fusion and the gift from about -16 to about -23; sky events from about -18 to about -25.
- The highest peak in the 17 moments recorded in the game is -7.3 dBFS: far from clipping, so the whole mix needs no limiter of its own.

## What is gone or weaker

All of this follows from the note on top: too loud, the rain, the clutter.

- **Rain**: gone from the cloud's knocking (`RevealRamp`), its rope and rodeo versions, the Common and Rare reveals and the thunder wings' film. It stays in the rainbow wings' film and in the storm event, 18 dB softer.
- **Storm air** (`BedStorm`): two of its four recordings, the churning steam and one of two winds.
- **One knock on the cloud**: the deep boom under knocks 2 and up, the thunder on knocks 3 and up, the thump on knocks 4 and up. Left: one blow and its note up the scale, and the horn under the last knock of a Legendary or rarer pet.
- **By the rule of lead and support**: about a third of the calls in the last flight session (290 of 839), a fifth in the new player's (54 of 259), a seventh in the hub (17 of 119). Most of them: ticks of counting numbers (125), crackles (21), falling stones (18), whooshes, cloth, feathers. Now and then also a sparkle, a ring, a wing beat or a second hit.
- **Softer than the rest**, on top of the 6 dB for everything: loops 12 dB, whooshes 8, beds 7, hits and other effects 3, ambience 3, frequent small sounds 1. The luck banner's slam 1.8.

## The creatures' moves (141 moves, 420 sounds)

- Before: the loudest moment of a move was 14.8 to 3.8 dB under the music's middle; 72 moves rang on for over a second, up to 5.7 s. Now 6.1 to 4.0 dB under it, and nothing is heard later than 0.6 s after the move.
- Real voices in place of a giant's breath, a brass trumpet and wind: 14 new keys (`VoiceHowl`, `VoiceElephant`, `VoiceLion`, `VoiceDragon` ...; sources in assets/audio/PICKS.md).
- `CreatureMoves`: at most two creatures are heard at once, a tapped one or the one of a reveal first, then his own, then the nearest. One that plays by itself is half as loud, another player's a third, and only within 35 studs.

## Wing beats

In the game since 27 December, one for each way to fly: `WingLeather` (dragon), `WingDry` (falcon), `WingSoft` (moth), `WingCloth` (glider), `WingPaper`, `WingGlass`, `WingMetal`. They are heard at about -50 LUFS, 21 dB under the music. No pair flies the hummingbird's way since the evening of 27 December: Paper Wings have the moth's sound, a little higher.

## Not checked

- By ear: nothing. Whether it now is quiet enough, or too quiet on a phone in a loud room, only a person can say. The one number to turn is `AudioConfig.Loudness`. Nor was a real phone tried.
- Frostfall's visit, the double-speed films, the opening of an airship crate and the other wing films were not recorded in the game; the films of the forge, the fusion, the gift and the sky events only as single moments.
- The creatures' moves with many players in one hub: the rule was tested with made-up pets only.
