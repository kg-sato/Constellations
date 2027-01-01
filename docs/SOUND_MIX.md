# How the game's sound is mixed

The owner, 2027-01-01: "Main issue now is the sound effects and audio. there are alot of different audio tracks at different cutscenes and different sections, and when the user decides to skip a part of it the transition isnt the smoothest. there also is the issue with sound effects with alot of them being prolonged or too impactful? Like some effects dont need to be as important / take up as much as they do."
The owner, 2026-12-27: "the sfx / background music i feel like for this game is way too loud. The rain in teh reveal section overpowers the music aswell as sfx, remove or really lower the volume of that. And there is alot of volume / sfx clutter in alot of the game sections".
Older rules that still hold: music never dims, ducks or stops for a sound; no sound is cut off; music fits wings, flying and mythology.
Nobody who worked on this can hear. Everything below is loudness and counting, not listening.

## The tunes

One for the hub, one for the flight, one for the reveals. Films have none of their own: the one that plays goes on.

| Where | Key | Piece | Key, beats a minute | Goes round | Heard, LUFS: full / on a phone |
|---|---|---|---|---|---|
| Hub, its windows and films, training, the way home | `MusicHub` | Suncatcher in the Window | C, 77 | 59 s | -28.7 / -31.1 |
| A flight and its fall, farthest section 1 to 3 | `MusicSky` | Adventure of the Skies (A) | G, 120 | 58 s | -29.0 / -30.8 |
| the same, 4 to 6 | `MusicStars` | Magical Tale | E minor, 93 | 98 s | -29.3 / -30.5 |
| the same, 7 to 10 | `MusicSpace` | Defender Of Men | F, 130 | 55 s | -28.8 / -31.0 |
| the same, 11 to 16 | `MusicMyth` | Keys To Freedom | C, 128 | 58 s | -29.0 / -30.8 |
| From the pick to the way home | `MusicReveal` | The Secret Miracle, its calm beginning | F and C, 110 | 17 s | -29.3 / -30.5 |
| A rare pet (Legendary or higher) or a boss, on its big moment | `MusicRise` | The Secret Miracle, its whole orchestra | F and A minor, 110 | 50 s | -28.4 / -31.4 |

- All of them lie within one step of C major (the keys are measured, not read from notes): each shares at least six of its seven notes with the hub's tune, and five with the reveals'.
- Every change crosses over 1.2 s (`AudioConfig.Cross`), with fades that add up to one loudness, and starts on a beat of the tune that plays. So it comes 0.3 to 1 s after the moment that asks for it.
- A tune that starts over crosses into itself between two places where it plays the same bar (`From`, `Till`).
- The hub's and the flight's tune go on where they were left; the reveals' always begins anew, and stays calm until a rare pet lifts it.
- A skip (`FilmEnd`) touches no tune. Of a rare pet whose film is skipped, the orchestra comes as its number lands.
- The flight's tune is chosen at the launch, by the farthest section he has landed in, and never changes on the way.
- `python tools/film_mix.py tune <key>` finds beat, loop and volume of another piece.

## Our rules

All numbers are in `src/shared/AudioConfig.luau`: `Loudness` (one number for the whole game) and `Kinds` (one row for each kind of sound).

1. The music is the reference: the middle of every tune is heard at about -29 LUFS, and at -31 on a phone's speaker (over 300 Hz). `Loudness = 0` would bring back the level of before 27 December.
2. Four things are big: the crash, a rare pet, a new section, a purchase. They may stand 4.5 dB over the music's middle and last 1.8 s. A call says so with `Big = true`.
3. Everything else is over soon, and its last 60 % is a fade (`Long`, in seconds after the start, or after the big moment of a whoosh or riser): a hit 0.8, an effect 0.75, a pet's voice 1.2, a button or money 0.7, a small sound 0.55, a wing beat, a tick or a whoosh 0.5.
4. Over the music's middle at most: hits and voices +1 dB, other effects 0, buttons and money 0, frequent small sounds and wing beats -1, whooshes -5, loops and beds -8 at their loudest place.
5. One sound leads. What would come within 0.3 s of it does not start, unless it is more important (`Rank`: whooshes and beats, effects, hits, big ones). A sound that has started is never cut for another.
6. Pet voices always play (`Star`).
7. The same small sound comes at most every 0.12 s, a whoosh every 0.3 s, a button every 0.07 s.
8. The limiter stays on the effects alone. On the whole mix it would press the music down under every hit, which the owner forbade.
9. A skip fades every effect of the skipped part out in 0.2 s, and what still waits does not start.
10. No rain in the pets' reveals.

Check after every change: `python tools/film_mix.py levels`, `cuts` and `holes` (offline), `tools/audio_check.py` (in the game), `tools/sound_trace.py run one skips` (a flight, and everything skipped), `report` and `table` of it.

## The first boot

Until 2027-01-01 the first voices of 66 keys were made before the music and all asked for at once, and the hub's tune stood behind them and behind the opening film's sounds: on a slow line it was the last to come. Now the order is: the hub's tune, the 25 common effects, then the attribute `AudioReady` (20 s at most), then the flight's and the reveals' tunes, then the rest. The loading screen waits for `AudioReady`, and the music begins as its clouds open (`CloudsOpen`). In three recordings it was heard in the same frame or the next one as the sound of the opening clouds. A slow line was not tried here (`tools/loading_ready.py` holds the music back for that).

## Before and after (1 January 2027)

Recorded in the game with `sound_trace.py`: one whole flight of a player with the second wings, a perfect launch to the seconds after the way home. Tunes before: the flight of 28 December (`last4_flight`), the last one with the films' own. Effects before: version 2219's sounds in the new, shorter flight (`p2before_one`, 74 s). Now: `p2c_one`, 69 s (`report`: no fault).

| | Before | Now |
|---|---|---|
| Tunes in the game | 48 keys, 47 recordings: 19 in playlists, 29 of films | 7 keys, 6 recordings |
| Tunes in one flight | 7 | 3 |
| Changes of tune in one flight | 8 | 3, and 1 more when a rare pet lifts it |
| Kinds of effect in the game | 231 keys | 225 keys |
| Effects heard in the flight | 278 | 258 |
| ...of them longer than 0.8 s / than 2 s | 131 / 39 | 18 / 0 |
| Half of them are shorter than | 0.52 s | 0.41 s |
| Different effects at once, on average / most | 1.3 / 6 | 0.7 / 4 |
| Effects louder than the music | 17 % of the time | 7 % |
| The effects' usual level (three quarters of the time under it) | -31.0 LUFS | -34.3 |
| The loudest effect | -25.1 LUFS, in the reveal | -27.0, the crash and the new section |

Offline, all 225 effects (each alone, at its full volume; every one with loudness and length: `assets/audio/LEVELS.md`):

| Kind | Keys | Usual loudness, LUFS | Usual length heard, s | Longest, s |
|---|---|---|---|---|
| Big: a rare pet, a gate, a purchase (and the crash) | 5 | -28.6 to -27.6 | 2.8 to 1.7 | 1.8 |
| Hits and prizes | 22 | -27.8 to -30.0 | 2.3 to 0.8 | 1.0 |
| Pets' voices | 5 | -31.3 to -34.5 | 2.9 to 1.1 | 1.2 |
| Other effects | 119 | -30.9 to -33.7 | 1.0 to 0.7 | 0.8, a riser or inhale 2.2 |
| Small, many a second | 8 | -37.0 to -37.6 | 0.3 to 0.3 | 0.5 |
| Ticks and wing beats | 16 | -50.5 to -51.8 | 0.5 to 0.4 | 0.5 |
| Whooshes | 17 | -35.6 to -37.7 | 1.4 to 0.5 | 0.9, a fall of a gift 1.8 |
| Buttons and money | 8 | -37.7 to -37.7 | 0.3 to 0.3 | 0.7 |
| Loops: wind, rain, fire | 6 | -43.3 to -47.3 | go round |  |
| Beds: the air of a place | 17 | -39.3 to -43.3 | go round |  |
| The hub's birds, the flight's wind | 2 | -41.4 to -44.4 | go round |  |

What leads in that flight, loudest first (how often, LUFS, seconds):

| Effect | Before | Now |
|---|---|---|
| `HitCrater`, the crash (the four others: cloud knocks, a shaken gift) | 3 times, -25.9, 2.8 | 4 times, -26.0, 0.8; the crash itself 1.2 |
| `RevealLegendary`, a new section landed in | once, -27.3, 2.8 | once, -27.2, 1.8 |
| `GateShatter`, a section's gate | 4 times, -30.0, 0.8 | 4 times, -28.1, 0.8 |
| `HitBoom`, the cloud's knocks and the number landing | 10 times, -28.9, 2.3 | 9 times, -31.4, 0.8 |
| `HitSub`, `HitBraam`, `HitThunder1`, `ChoirHit` under and over them | 6 times, up to -25.8, 1.8 to 5.3 | 3 times, up to -28.3, 0.8 |
| `LaunchThump`, the takeoff and knocks | 8 times, -30.3, 1.4 | 4 times, -33.0, 0.7 |
| `Heartbeat`, before the number lands | 6 times, -30.5, 0.5 | 4 times, -33.7, 0.5 |
| `RingChime` with `RingBody`, a hoop | 42 times, -38.9, 1.1 | 40 times, -40.3, 0.5 |
| `TimingTick`, the number that counts | 46 of 75 asked, -44.6, 0.06 | 42 of 71, -45.6, 0.05 |
| `Purchase` (not in this flight) | -32.0, 0.9 | -28.4, 0.9 |

## Every skip

Real taps, as soon as a film can be skipped (`sound_trace.py run skips`, `skipfilms`, `joinskip`; traces `p2b_` and `p2a_`). "Level" = both tunes of a crossing added up, 1.00 = as loud as one alone.

| Skipped | The music | Level | Effects of the skipped part |
|---|---|---|---|
| Opening film of a new player | hub's tune goes on, flight's 1.0 s after the launch | 1.00 | gone in 0.35 s |
| Takeoff | hub to flight, the crossing already under way goes on | 1.00 | gone in 0.35 s |
| The fall | flight to reveals, 0.35 s after the pick opens | 1.00 | gone in 0.35 s |
| The reveal, cloud and world | the reveals' tune goes on | 1.00 | gone in 0.35 s |
| The way home | reveals to hub, 0.5 s after the landing | 1.00 | gone in 0.35 s |
| A pair of wings, a gift, a boss' egg, a finished page, each in its middle | the hub's tune goes on | 1.00 | gone in 0.35 s |

- In all of them: no music for 0 s, no tune cut, restarted or moved (`report`: no "music gap", "music dips", "music jumps", "music restarts" or "two tracks"), no more than three effects in the half second after a skip.
- Found on the way and mended: the blow of a landed number rang on for 0.9 s after a tap, because it was dying away by itself already.
- The pick and the count cannot be skipped; windows have no film with a tune.

## What is gone or weaker

From the owner's words of 1 January ("alot of different audio tracks", "prolonged or too impactful"):

- **The films' own tunes**: 29, of all wing films, gifts, eggs, fusion, the finished page, the sky events, Frostfall's opening, the fall, the cloud's knocks, the reveals, the bosses, the way home and the opening film.
- **Playlists**: four of the hub's five tunes and six of the flight's ten. Boreas' festive music (four tunes) and the winter tune of Frostfall's weeks.
- **Tails**: every effect longer than its kind may last, 131 of 278 in one flight. What begins slowly starts nearer to its moment (40 keys: gusts, chimes, a wolf's howl).
- **The second and third sound of a moment**: in the cloud's knocks, the takeoff and the landings mostly the sub, the horn, the choir and the thunder over one blow.
- **Softer**: hits 2.5 dB, effects, voices and whooshes 2, loops and beds 4, ambience 3, wing beats 1, small sounds 0.5. **Louder**: a purchase 4, a section's gate 2.
- Six sounds nobody played any more.

From the note of 27 December: no rain in the reveals (it stays in the rainbow wings' film and the storm event), two of the storm air's four recordings, and the 6 dB for everything.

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

## The creatures' moves (141 moves, 420 sounds)

Measured on 27 December; since 1 January they are 2 dB softer and over within 1.2 s.

- Before: the loudest moment of a move was 14.8 to 3.8 dB under the music's middle; 72 moves rang on for over a second, up to 5.7 s. Now 6.1 to 4.0 dB under it, and nothing is heard later than 0.6 s after the move.
- Real voices in place of a giant's breath, a brass trumpet and wind: 14 new keys (`VoiceHowl`, `VoiceElephant`, `VoiceLion`, `VoiceDragon` ...; sources in assets/audio/PICKS.md).
- `CreatureMoves`: at most two creatures are heard at once, a tapped one or the one of a reveal first, then his own, then the nearest. One that plays by itself is half as loud, another player's a third, and only within 35 studs.

## Wing beats

In the game since 27 December, one for each way to fly: `WingLeather` (dragon), `WingDry` (falcon), `WingSoft` (moth), `WingCloth` (glider), `WingPaper`, `WingGlass`, `WingMetal`. They are heard at about -51 LUFS, 22 dB under the music. No pair flies the hummingbird's way since the evening of 27 December: Paper Wings have the moth's sound, a little higher.

## What only an ear can judge

1. Whether the six tunes please, each on its own and where they cross (hub to flight, flight to reveals). Only their key, beat and loudness were matched.
2. Whether one calm hub tune of 59 s gets tiresome in a long stay. `tune` in `film_mix.py` prepares another one in a minute.
3. Whether the reveals' orchestra on a rare pet feels like a reward, and whether its calm beginning (17 s that go round, twice in an ordinary reveal) is too calm or too short.
4. Whether the short effects sound cut: every one fades over its last 60 %, but a bell or a choir of 0.8 s is unusual.
5. Whether the effects are now too quiet on a phone in a loud room. The one number for all of it is `AudioConfig.Loudness`, the one for each kind its `Level`.

The hub was recorded anew (`p2c_hub`: windows, training, purchases, the tune starting over, the sliders, a death): one tune all the way, no fault.

Not checked: a real phone; the other wing films, Frostfall's visit, the airship and the double-speed films were not recorded anew.
