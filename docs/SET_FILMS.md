# Films on a set of their own: how to make one (2026-12-23)

The owner, 2026-12-23: "Some of our animations / cutscenes are repetitive / isnt different enough. The forge cutscenes are basically
all the same and some of the cutscenes are too similar." So every pair of wings has a film of its own: another genre, another place,
another maker, another camera, another way the stats come, another last picture, other gestures, other sounds. Never copy a beat, a
camera move or a closing picture from another film. The standard the owner set for a wing film: "a whole cutscene with the new wings
and the character looks at themselves and around their character, staring at the new wings in different angles and moving their head,
and it shows the three stats 1 by 1". The camera rules of `docs/FILM_PLAN.md` section 1 hold here too.

## 1. What must be true of each

- Whole film 17 to 21.5 real seconds, short cut 6 to 8 (a second pair within a minute and a half). The short cut is the same film's
  best moments, not another one.
- He acts: the avatar's face is painted, so the whole body speaks. No salute, no arm straight up beside the head. Own poses for this film;
  of the shared reactions at most two. He reacts to what happens before the camera cuts away.
- He looks at the new wings from at least two sides with his head moving along them, in this film's own way (a mirror, a shadow, a shard).
- The three stats come one by one, each on a beat of the action, never as a row at the end. By the last picture all three stand beside him
  with the name; nothing covers his face, the name or a card, on PC and on the phone. No other words on the screen, ever.
- Every shot moves and lasts 1.2 to 3.6 s (a long travelling shot may last longer if things happen all along it). Three depths in every wide
  picture: something close, the action, something far. No flat empty background, no even sky filling half the picture.
- One slow-motion beat with a hard snap out of it; a held breath of silence before the biggest hit.
- The look: one blocky cartoon style with the block clouds' soft light (`tools/art/setkit.py` paints it in). Chunky shapes with round
  edges, closed and filled from every side, nothing cutting through anything, no thin sheets, no flat single-colour walls.
- It runs at 60 frames a second: under 60,000 triangles and about 60 draw calls in view, particles under 500 on the phone.
- Reduced Motion (`2_r`): still views, no slow motion; it must still tell the story. A skip (`2_k`) lands in the last picture.

## 2. Work in this order

1. Read the film's story in section 6, then this file. Look at two or three references on the web (film or game shots of that genre).
2. Models: `tools/art/wing_sets_<name>.py` with the kit (its header explains it; `tools/art/softkit.py` holds the shapes and paints,
   `tools/art/filmkit.py` the grids). Look at `qa/lab/models/<Pack>_<Model>.jpg`.
   `"/c/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -t 4 -P tools/art/wing_sets_<name>.py -- views 2>&1 | grep "MODEL\|VIEW\|PACK\|Error\|line"`
   Every model's name begins with the pack's name (`MoonShard`, `JetsDeck`): two packs with a model of one name overwrite each other. Look at the views
   before you put a pack into the game: each new version is an upload to the owner's account (automatic in film_lab), so gather your changes.
   Do not build what the place has already: see the list in section 5. The way from the kit into the game was tested on 2026-12-23: sizes, directions
   (+X right, -Z front) and colours arrive as they are in the views.
3. The film: `src/client/Cine/Sets<Name>.luau`. Begin with the skeleton in section 4 and get every shot standing before you polish one.
4. `python tools/film_lab.py <name> <tier>` puts both into a running game, plays it and gives a sheet with three pictures a shot. It
   waits for its turn at Studio (others test too), so run it in the background and do not poll. Several cases in one call cost little:
   `python tools/film_lab.py moon 5 5_s`, then the phone: `python tools/film_lab.py moon 5 5_s dev=phone_20x9`, then `5_r 5_k`.
   `python tools/film_lab.py --still qa/lab/<clip>.mp4 4.2 9.8` = full-size pictures of the film's seconds 4.2 and 9.8.
5. Look at the sheets with the eyes of the owner: is every picture beautiful, readable, different from the other films? Is he visible and
   big enough? Anything empty, cut off, dark, flickering, floating? Fix and film again until nothing is left. Never report what you did not see.

Never touch Studio another way, never start or stop Play yourself, never run `ship.py`, never commit, never edit files that are not yours
(`Sets.luau`, `Scenes.luau`, `AudioConfig.luau`, `CineUI.luau` ...: say in your report what you would need there). The repo is edited through the
shell (heredocs, python), with LF line ends.

## 3. The toolbox

**Set space.** The set's 0, 0, 0 is the middle; +X right, +Y up, his look and a model's front go to -Z. `w.P(x, y, z)` = the world point,
`w.Space` = the CFrame. The engine draws nothing much farther than 1600 studs from the lens. In `Shots` a Vector3 is in set space, a function Weak graphics levels draw only 500, 800 or 1,200 studs far: whatever the picture needs stands nearer than 500.
must return a WORLD point.

**w** (the world): `Set` (what Build returned), `Folder`, `Data.Tier`, `Short`, `Calm` (Reduced Motion), `Me` (him), `FX`, `Film` (its `.T` = scene second),
`St` (the stage: `St.cine.Title`, `St.cine.WingStats`, `St.punch(fov, s)`).
- `w.Prop(name, cf, scale)` clones a model of Assets.FilmSets or Assets.CorridorProps; returns the Model (`:PivotTo(w.Space * cf)` moves it)
- `w.Cloud(name, cf, scale, color)`: the block clouds: `SeaFar Wad1 Wad2 Tower1 Tower2 Bank Puff1 Puff2 Thunderhead`; `w.Sea(top, k, color, n, mid, rows)` a cloud sea of tiles 300 k wide (k up to 6.8)
- `w.Light(range)` a PointLight on a part of its own (`.Parent.Position`), `w.Emitter(cf, size, spec)` particles (FXKit.emitter's spec), `w.Flow{ From, To, Side, W0, W1, Speed, Tile, Alpha, Fade, Tex }` a running stream or beam,
  `w.Band{ At, R, H, Lean, Cone, Tex, Speed, Glow }` a ring of cloud or light round the set (`.Set(color, shows)`), `w.Drift(parts, degrees a second)`, `w.Show(list, on)`
- `w.Sfx(key, opts)`, `w.Shake(m, s)`, `w.Flash(color, up to 0.3)`

**FX** (all in world space): `Chunks{ At, N, R, Dir, Spread, Speed, Size = {a, b}, Life, G, Drag, Colors, Glow, Cool }` flying blocks, `Ring{ At, R0, R1, Sec, H, Color, Floor, Stones }` a shock wave,
`Dust{ At, N, R, Out, S0, S1, Life, Color, Alpha, Rise, Dir, Spread, Clear }`, `Puffs{ At, N, R, Vel, Out, S0, S1, Life, Color, Alpha, Flat }` block puffs, `Stream{ From = fn, To = fn, N, Sec, Over, Arc, R, Size, Near, Colors, Glow, Land = fn }` blocks that fly from one place to another,
`Fire(1..4, { Size, Color, Wake, Smoke }).Set(pos, on, way)`, `Burst(name, layersFn, cf, color, scale)` particles (layers from `FXKit.recipe`: `embers(n, speed) twinkles(n) ...`, `Sets.Core(size)`), `Air(spec)` = what hangs in the air round the lens (dust, snow, rain). Pools: 110 blocks (64 on phones), 16 puffs, 3 rings, 4 dusts.

**Sets**: `Smooth(u)`, `Span(T, a, b)` 0..1, `Curve(points)` -> fn(u) -> point, direction; `Vivid(c, s, v)`, `Warm(c)`, `Parts(model, key)` (the parts named <Model>_<key>...), `Paint(parts, color)`,
`Wings(tier, w.Folder)` = a loose pair of wings of any size (its moving pieces are TopInnerL TopOuterL BottomInnerL BottomOuterL and the same with R, each with its ...Glow; show or hide `.all[i].p` to build a pair up piece by piece): `:Pose(cf, innerFlap, innerSweep, outerFlap, outerSweep, scale)`, `:Show(on)`, `.Span`, `.Attach`, `.all` (every part: `{ p, glow, outer, side, color, mat, trans }`).

**Me**: `Feet` (world CFrame of the ground under him, looks along -Z), `:FlyAt(worldPos, dir, roll, lean)` with `Flying = true`, `Grounded` (feet are put on the ground), `Look` (world point his head follows), `Extra` (angles on top of the pose), `Torso Head Hand Root`,
`:Mode("idle" | "fly" | "flare" | "hover" | "lie" | "charge")` the wings' own motion, `:Flap(amp)` one hard stroke, `:ShowWings(on)`, `:Wear(tier)`, `:Bend(left, right)` = `{ innerFlap, innerSweep, outerFlap, outerSweep }` degrees on top, `:Tip(left)` a wing tip's place.
`Track = { { T, "pose or reaction", blend seconds }, ... }`. Poses are tables in `BodyPose.POSES` (radians; +x swings a hanging limb forward; a raised arm out to the side is Z: left arm -, right arm +): add your own there from inside your module, with names that start with your film's.
Reactions (they play themselves): handsToCheeks handsOnHead mouthCovered jumpForJoy fistPull kneesGiveWay leanCurious peekFingers shieldFace bellyLaugh backAway startleJump clapping wipeEyes bowledOver pointAtIt. The other films use handsOnHead, mouthCovered, startleJump, shieldFace, openArms and leanCurious far too often: leave them.
`me:Twin(w.Folder)` = his mirror image with his wings: in `Late` call `twin:Step(w.P(x, y, z), normal, turn, wings)` (a point of the mirror and its normal, world space; no normal = hidden; turn = this mirror shows him turned by so many degrees; wings = a loose pair it shows instead of his).

**Stats and name.** `w.deck = w.St.cine.WingStats(w.St, tier)` in `Film`; cards 1 SPEED, 2 FLIGHT TIME, 3 WING POWER. `deck.enter(i, UDim2 at, "Left" | "Right" | "Top" | "Bottom" | "Drop" | "Float", seconds, degrees)`, `deck.show(i, at, from)` springs up,
`deck.follow(i, fn)` before show = it sits at a world point, `deck.count(i, seconds)` runs the number up, `deck.streaks(i)`, `deck.slam(i, at)`, `deck.dock(i, slot)`, `deck.column(stagger)`, `deck.final()` (a skip: everything stands at once in the column at the right), `deck.hide()`. `deck.cards[i].holder` is the Frame, for a tween of your own.
A card is about 0.2 of the picture wide and 0.17 high; keep it between 0.16 and 0.84. The black bars take 9 % above and below; "Click anywhere to skip" stands in the lower one.
`w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold" | "sky" | "white" | a Color3, At = UDim2 (its top middle), Size = UDim2 })`.

**Sounds.** A key that is not there is silent, so write the planned ones in now; `Opts = { Land = s }` aims the sound's hit s seconds later, `Volume`, `Pitch`, `For`.
There are: HitSub HitBoom HitBraam HitMetal HitGlass HitThunder1 HitThunder2 HitCrater HitMagic Whack WhooshFast WhooshBig WhooshLow WhooshBy WhipPan RiserShort RiserLong RiserReverse Hush(a held breath: `For`, `To`) WingFlap WingFlapBig WingUnfurl WingSlam WingJet WingCrystal FeatherFlutter ClothRush
RockDebris ChainRattle StoneRise BodyThud Heartbeat BreathIn Charge Whirl StormGust WindHiss CloudCrackle CloudShatter EggCrack SpeedRush GlideShimmer SparkleRise ChoirHit ChoirSwell HarpGliss BellToll CrystalRing RingChime TimeStop TimeResume FireWings Fanfare LaunchWhoosh LandingBoom PetYelp PetJoy
Loops: BedStorm BedSky BedTemple BedVoid RainLoop EmbersLoop. Each film's own are listed with its story; a film has one Bed and one Cue (its music; `Land` puts its big moment on yours).

## 4. The skeleton

It ran on 2026-12-23 as it stands here (take it, give it your name, throw its shots away). `Slot` is the pack's name.

```lua
--!nocheck
-- Cine/SetsX: what happens in it, in a few lines
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Rainbow", Once = true } -- Once: the set goes again after the film
local TX, R = FXKit.T, FXKit.recipe
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE = Color3.new(1, 1, 1)

do -- this film's own poses, in degrees
	local function D(x, y, z) return V(rad(x), rad(y or 0), rad(z or 0)) end
	BodyPose.POSES.xLookLeft = { Waist = D(-4, 22), Neck = D(-14, 48, 8), LArm = D(16, 0, -42), RArm = D(6, 0, 10), LElbow = D(26), RElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
end

-- key times in scene seconds: everything below follows from them, so both cuts share all of it. A beat the short cut leaves out lies before 0
local WHOLE = { snap = 2.4, stats = { 4.2, 5.8, 7.4 }, hero = 9.0, Length = 11.5 }
local SHORT = { snap = 1.2, stats = { 2.2, 2.6, 3.0 }, hero = 3.6, Length = 5.6 }

function X.Build(w) -- once: what stands there
	local S = {}
	S.sea = w.Sea(-40, 4, WHITE, 2)
	S.puff = w.Cloud("Bank", CF(0, -22, 0), 1)
	S.towers = { w.Cloud("Tower1", CF(-420, 60, -700), 1.6), w.Cloud("Tower2", CF(460, 40, -820), 1.8) }
	S.pool = Instance.new("Part") -- see-through, so that his mirror image shows under it
	S.pool.Anchored, S.pool.CanCollide, S.pool.CanQuery, S.pool.CanTouch, S.pool.CastShadow = true, false, false, false, false
	S.pool.Material, S.pool.Color, S.pool.Transparency = Enum.Material.SmoothPlastic, Color3.fromRGB(120, 190, 255), 0.55
	S.pool.Size, S.pool.CFrame, S.pool.Parent = V(60, 0.4, 60), w.Space * CF(0, -0.2, 0), w.Folder
	return S
end

function X.Film(w) -- every run: this run's colours, wings, shots and cues
	local tier = w.Data.Tier or 2
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX = if w.Short then SHORT else WHOLE, w.Me, w.FX
	w.K, w.def = K, def
	w.old = Sets.Wings(old.Tier, w.Folder) -- the pair he comes in; his own are the new ones
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.twin = me:Twin(w.Folder)
	local function chest() return me.Feet.Position + V(0, 4, 0) end
	local shots, cues = {}, {}
	local function shot(o) table.insert(shots, o) end
	local function cue(t, o) if t >= 0 then o.At = t table.insert(cues, o) end end
	local function sound(t, key, opts) cue(t, { Sfx = key, Opts = opts }) end

	sound(0, "BedSky")
	sound(K.snap - 0.25, "Hush", { For = 0.25, To = 0.1 })
	cue(K.snap, { Sfx = "WingUnfurl", Shake = { 1, 0.4 }, Do = function()
		FX.Burst("XSnap", function() return FXKit.layers(R.embers(24, 50), R.twinkles(14)) end, CF(chest()), def.Colors.Primary, 1)
		FX.Ring({ At = w.P(0, 0, 0), R0 = 3, R1 = 70, Sec = 0.6, H = 10, Color = def.Colors.Primary })
		me:Flap(1.6)
	end })
	for i, at in { UDim2.fromScale(0.2, 0.36), UDim2.fromScale(0.2, 0.56), UDim2.fromScale(0.2, 0.76) } do
		cue(K.stats[i], { Sfx = "RingChime", Do = function()
			w.deck.enter(i, at, "Left")
			w.deck.count(i, 0.6)
		end })
	end
	cue(K.hero, { Keep = true, Sfx = "Fanfare", Do = function(film) -- the last picture; a skip comes here (then film.T is past it)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "sky" })
		if film.T > K.hero + 0.3 then
			w.deck.final()
		end
	end })
	shot({ At = 0, Cam = { V(-30, 6, 60), V(-10, 5, 30) }, Look = chest, Mm = { 22, 28 }, Hand = 0.2 })
	shot({ At = K.snap - 0.1, Cam = { V(0, 2, 26), V(0, 3, 20) }, Look = chest, Mm = 30 })
	shot({ At = K.stats[1] - 0.2, Cam = { V(12, 5, 14), V(9, 6, 12) }, Look = chest, Mm = 35, Soft = 0.3 })
	shot({ At = K.hero, Cam = { V(-3, 2.4, 16), V(-4, 3.2, 21) }, Look = { V(-3, 5, 0), V(-4, 6, 0) }, Mm = { 34, 26 }, Ease = "Out" })
	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1.1,
		Track = { { 0, "stand", 0.01 }, { K.snap - 0.3, "crouch", 0.25 }, { K.snap, "stand", 0.15 }, { K.stats[1] - 0.1, "xLookLeft", 0.4 }, { K.hero, "fistPull" } },
		Slow = { { At = K.snap + 0.1, Speed = 0.2, For = if w.Short then 0.5 else 1, In = 0.08, Out = 0.12 } },
		Look = { Sky = tier, Turn = 0, Haze = WHITE, Cloud = Color3.fromRGB(150, 170, 230), Light = { ClockTime = 15, Brightness = 2.3, ExposureCompensation = 0, FogEnd = 9000, Ambient = Color3.fromRGB(110, 112, 140),
			OutdoorAmbient = Color3.fromRGB(130, 134, 164), AtmosphereDensity = 0.2, AtmosphereColor = Color3.fromRGB(200, 214, 255), AtmosphereDecay = Color3.fromRGB(90, 100, 160) } },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
		end,
	}
end

function X.Step(w, film, dt) -- once a frame, before the bodies: everything that moves, from the scene second
	local T, K, me = film.T, w.K, w.Me
	me.Feet = w.Space * CF(0, 0, 0) * CFrame.Angles(0, math.pi, 0) -- he looks at the lens
	me:ShowWings(T >= K.snap)
	me.Look = if T < K.snap then w.P(0, 30, -20) else nil
end

function X.Late(w, film) -- after the bodies: what hangs on him
	local T, me = film.T, w.Me
	w.old:Show(T < w.K.snap)
	w.old:Pose(me.Torso.CFrame * w.old.Attach, 4 * math.sin(T * 2), 0, 3, 0)
	w.twin:Step(w.P(0, 0, 0), Vector3.yAxis)
end

function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function X.Door(w) -- while he rises into the cloud
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	w.old.Model:Destroy()
	w.twin:Destroy()
	w.deck.hide()
end

return X
```

Shots: `{ At, Cam, Look, Mm, Hand, Roll, Ease, Soft, Blend, Pace, Grade = { Tint, Contrast, Saturation, Brightness, In } }`: Cam and Look are a point, a function or a list of points
the lens travels along; Mm 20 to 28 wide, 35 action, 65 to 85 faces, 80 to 135 flat and far. `Pace` = real seconds a scene second takes. `Slow` = `{ At, Speed, For = real seconds, In, Out }`. The header of
`src/client/Cine/Film.luau` has every field. The cloud that brings him opens over the first 0.8 s of the film and closes over the last 0.5 s: put nothing important there.

## 5. What is there already, and traps

- Models in the place, with their sizes (clone them with `w.Prop`): CorridorProps: RainbowArch 256x133x28, StormCitadel, StormAnvil, TeslaCoil, LightningMonolith, MoonTempleArch, LunarAsteroid, FacetedPlanet,
  SaturnGiant, ArmillaryRing, StarChartDisc, GalaxyMonolith, BlackHoleMega, LensRing, FrostIsle, GlacierRing, CryoShard, CrystalComet, Mothership, TechPlate, TrussRing, BeamRing, OlympusPeak, OlympusCliff,
  PantheonDome, PantheonColonnade, SkyTemple, TempleIsle, RuinPillar and 68 more; FilmSets: FarPeak FarTemple FarWings FarForge HallBay HallColumn HallGate HallPlinth HallRotunda. All names and sizes: `qa/lab/models.txt`.
  Use them for what stands far off; what the film is about is built new.
- Test pictures show a player with a white suit-and-tie blocky avatar; real players have any avatar, R6 or R15, big or small. Take places from `me.Torso`, `me.Head`, `me.Hand`, not from numbers.
- Neon meshes bloom: a large one is a white sheet. Glow in small pieces; for large faces use SmoothPlastic in a bright colour with an `Emitter` or `Flow` over it.
- A raised hand hides his face from the front; a wing closer than 6 studs to the lens fills the picture. Look at the middle picture of every shot.
- What `Step` does must follow from `film.T` alone (slow motion, skips): no `task.wait`, no tweens for the action, no `os.clock`. `dt` is scene time.
- A flash may be 0.3 strong at most and never twice in a second.
- Parts of your own: Anchored, CanCollide, CanQuery, CanTouch, CastShadow all set. Make them in `Build`, move them in `Step`; nothing new every frame.
- `ghost` bugs: a model is out of sight with `Parent = nil`, a part with Transparency 1. Hide what a shot does not need: it costs time on phones.
- His mirror image (`Twin`) is not cut off at the edge of a pane: a pane that mirrors him must be larger in the picture than he with his open wings (about 18 x 12 studs), or have something solid round it.
- Bodies ride on `me.Feet`; if feet float or sink, set `me.Grounded` right (true = on the ground).

## 6. The films

Fifteen pairs, fifteen kinds of film. The times are real seconds, a guide and no law; the genre, the place, the camera rule, the way the stats
come and the last picture are the film's own and stay. He always comes in the pair before (named below).

| Tier | Wings | Film | Kind | Module, pack, script |
|---|---|---|---|---|
| 2 | Rainbow | The ride | one long joyful ride | SetsRainbow, Rainbow, wing_sets_rainbow.py |
| 3 | Thunderbolt | The duel | hunted, then hunter | SetsThunder, Thunder, wing_sets_thunder.py |
| 4 | Aero Jet | The launch | a machine puts him together | SetsJets, Jets, wing_sets_jets.py |
| 5 | Lunar Crystal | The seed | a silent discovery | SetsMoon, Moon, wing_sets_moon.py |
| 6 | Galaxy Starlight | The drawing | he draws the sky | SetsStars, Stars, wing_sets_stars.py |
| 7 | Magma Core | The forge | a giant smith | SetsForge (stays as it is) |
| 8 | Frost Phoenix | The hatching | a friendship | SetsPhoenix, Phoenix, wing_sets_phoenix.py |
| 9 | Cyber Mecha | The level | an old video game | SetsArcade, Arcade, wing_sets_arcade.py |
| 10 | Void Raven | The haunting | dark and strange | SetsRavens, Ravens, wing_sets_ravens.py |
| 11 | Olympian | The knighting | a ceremony | SetsOlympus, Olympus, wing_sets_olympus.py |
| 12 | Astral Glass | The frozen second | time stands still | SetsGlass, Glass, wing_sets_glass.py |
| 13 | Sandglass | The tomb | a treasure hunter's narrow escape | SetsTomb, Tomb, wing_sets_tomb.py |
| 14 | World Tree | The dance | a night of music in the wood | SetsGrove, Grove, wing_sets_grove.py |
| 15 | Starsea | The catch | a silly fishing trip | SetsLagoon, Lagoon, wing_sets_lagoon.py |
| 16 | First Light | The last night | he pulls the sun up himself, all his wings help | SetsDawn, Dawn, wing_sets_dawn.py |

### 2 Rainbow: the ride
Place: a green valley of block hills, 900 studs long, with waterfalls at its sides and a round pool with stepping stones at its low end. It begins almost
without colour (grade Saturation -0.6, rain, slate light) and gets its colours back along the ride; it ends in golden sun after rain. Sky 2.
Build: the rainbow as a slide of seven thick round-edged bands (each a mesh of its own, about 5 studs wide) that runs out of the clouds 260 studs up, down in a long S with a banked
bend through a waterfall and ends in a ski jump over the pool; hills, trees, falls, pool, stones.
Camera: it never stands still: the ride is one long travelling shot (6 to 7 s) that swings from behind him, under the bend, to before his face and back.
- 0 to 2.2: rain. He sits on a high ledge with his knees up and holds his paper wings over his head like an umbrella; drops run off them. Behind him the grey valley.
- 2.2 to 4: the cloud tears, a sunbeam walks across the valley to his toes, the drops in it turn to sparks of colour, the slide shoots out under his feet and he rows with his arms.
- 4 to 11: he rides it standing sideways like a surfer. Seven harp notes: at each one band lights up, its colour floods the hillside beside it, and one more piece of the new wings stands on his back
  (both lower inner ones, then the other six one by one; the waterfall has washed the paper pair away). He wobbles, laughs, holds a hand into the water he races through.
- 11 to 13.2: the ski jump. Slow motion at the top, the sun behind him: the wings open whole for the first time, seven ribbons of colour run off their tips.
- 13.2 to 17.5: he skims over the pool. The water is a mirror (Twin): he looks down at his wings, rolls onto his back to see the real ones; his toe strikes the water three times and out of each splash a stat jumps (Bottom).
- 17.5 to 20.5: last picture: he stands on the middle stone, wings half open and dripping light, his mirror image under him, the rainbow over the whole picture; the three cards in a row low in the picture, the name above.
Sounds: RainLoop, CueRainbow, HarpNote (one key, `Pitch` 1, 1.12, 1.26, 1.33, 1.5, 1.68, 1.89), SurfRide, WaterSplash.

### 3 Thunderbolt: the duel
Place: night. A crooked spire of black slate, 300 studs high with a top 40 wide, over a black storm sea; round it six leaning iron rods as tall as towers; thunderheads all round, rain. Sky 3. Nearly black blue, white and cyan light.
Camera: hand-held, whip pans, cuts on lightning strikes; the quickest film of all. Only the catch is slow and still.
- 0 to 1.6: black. A flash: the spire, tiny him on top. Black. A flash, nearer: his rainbow wings whip in the wind. Black. A flash on his face.
- 1.6 to 5: bolts hunt him: the first strikes the rod beside him and throws him sideways (he rolls), the second splits the rock at his feet (he leaps backwards), he turns round and round, out of breath.
- 5 to 6.4: he stops running. He looks straight up. Silence. He holds up one open hand.
- 6.4 to 8: slow motion: the third bolt comes down into his fist. He holds it like a spear, it presses him onto one knee, the light goes through everything.
- 8 to 9.6: he drives it into the rock before him. Thunderclap: the rainbow wings are gone in sparks, the new pair stands open from one frame to the next, and for that moment the lightning in the whole sky has the shape of his wings.
- 9.6 to 14.5: he is lightning himself: three zigzag dashes from rod to rod; at each stop he freezes in another shape (crouched on the tip, hanging by one hand, standing with folded wings) and looks back over a wing, and a stat strikes in like a bolt (`slam`). His zigzag stays burning in the sky.
- 14.5 to 16: straight down past the lens, back onto the spire: a landing on one knee that throws sparks and slates.
- 16 to 20: last picture: low and close he stands up right of the middle; a small spark walks from tooth to tooth along his wing to his finger, he pokes it, gets a shock, jerks back and laughs. Cards in a slanted pile at the left, name slammed in above.
Sounds: BedStorm, CueThunder, BoltStrike, BoltHold, ZapDash, HitThunder1, HitThunder2.

### 4 Aero Jet: the launch
Place: a flight deck that floats over a sea of cloud in golden evening light: a white and orange runway 240 x 44 studs with rows of lights, a round turntable, a blast shield, a round tower with windows, a wind sock, parked toy jets; four robot arms (foot, upper arm, forearm, gripper as separate meshes, 24 studs reach). Sky 1 or 11.
Camera: machine eyes: fixed or on rails, exactly straight, exactly from above or the side, no hand-held; it breaks loose only with the start.
- 0 to 2.2: straight down from above: he stands in the middle of the turntable, rings of lights switch on around him, one, two, three.
- 2.2 to 5.5: the four arms rise together. Two lift the thunder wings off his back (he peeks left and right), one pushes his chin up and his back straight, two bring the new pair part by part: clank, clank, clank, at each lock another fixed eye and he is pulled up onto his toes.
- 5.5 to 11.5: the check, three tests, each with its stat sliding in like a gauge: the turbines spin up (from the side, his hair blown flat, SPEED); light runs along the wing's edge from root to tip and his head follows it (FLIGHT TIME); the burners fire while the arms still hold him, he hangs out flat like a flag (WING POWER).
- 11.5 to 13.5: the arms let go, he drops into a sprinter's start, the blast shield rises behind him, lights run down the deck: red, amber, green. Held breath.
- 13.5 to 16.3: catapult. The lens rides on the wing, then beside him over the edge; for a heartbeat he falls; then a ring of cloud, a roll round the tower, the wind sock whips.
- 16.3 to 20.3: last picture: he flies in formation with the lens over the cloud tops in the low sun, banks left and right and looks along each wing, pats a turbine. He banks past on the left, one jet big at the lower right edge; the cards climb like stairs at the right, the name low at the left (all ten closings: the ledger, FILM_LEDGER.md).
Sounds: BedHangar, CueJets, RobotArm, ClampLock, TurbineSpool, CountBeep, Afterburner, SonicBoom.

### 5 Lunar Crystal: the seed
Place: the moon: grey-lilac dust, a crater 300 studs wide with a sharp rim, small boulders, one crystal bud in its middle; a huge blue planet rises behind the rim. Black sky with few stars, one hard cold light, long shadows. Sky 5.
Camera: slow and long: few shots, some very near, some from very far. No music before the crystal speaks, only a low hum and his breath.
- 0 to 3: from very far: a tiny figure bounds along the rim in slow low leaps; each landing sends a slow ring of dust out.
- 3 to 5.4: low and near: he finds the bud, crouches, taps it with one finger. One clear note. Light runs out from it in veins under the dust.
- 5.4 to 9: crystals grow out of the ground towards him, past the lens, past his face (his eyes in a facet); he backs away, they close over him like a geode. Dark, only a glow inside.
- 9 to 11: from far: a ball of crystal in the crater beats with light twice. A crack. In slow motion and without a sound it opens, the shards drift apart, behind it the planet stands full in the sky.
- 11 to 13: the shards stop, turn round all together and come back to his back one by one, ping, ping, ping, up a scale: two wings.
- 13 to 18: he floats, weightless, and turns slowly. Three tall shards hang around him as mirrors (Twin); each shows him from another side, he cranes his neck to see, and out of each a stat floats up (Float).
- 18 to 21: last picture, a poster: he small on the crater's rim, the planet huge behind him, light through the wings; the name large under the upper bar, the cards in a row under it. He makes one slow happy leap.
Sounds: BedMoon, CueMoon, MoonStep, CrystalPing (Pitch climbs), CrystalGrow, CrystalRing.

### 6 Galaxy Starlight: the drawing
Place: open space, no ground at all: coloured mist, slow rocks, a ringed planet far off, and some 24 stars, blocks of light, that hang at all depths and make a pair of wings 600 studs wide only when seen from one place. Sky 6.
Camera: size is the whole film: from his nose to a picture in which he is one spark. Once from straight above.
- 0 to 2.4: he drifts asleep, upside down, the crystal wings dim. A small star comes by, circles his head, bumps his nose. He wakes, grabs for it, misses.
- 2.4 to 4: it darts off, stops, waits, darts off. He goes after it.
- 4 to 11: from star to star. Each one he touches flares up (a note, up a scale) and a golden line stays behind him; the lens rides behind him, beside him, then every cut stands farther off. He has no idea what he is drawing.
- 11 to 13: from very far: the lines are a pair of wings across the whole sky and he is a spark at their heart. He looks round. He understands: his arms sink, then open.
- 13 to 15.4: the sky beats those wings once, all stars stream with them, then they fold and fall into him like a book that shuts. Dark. The wings on his back light up star by star in the same pattern.
- 15.4 to 18: from straight above, turning slowly: he lies on nothing with his wings wide and looks along one, then the other, and touches a star on it; three stars leave the wings, swell, and are the stats.
- 18 to 21: last picture: from below, he stands on a tiny round planet, the great constellation faint behind him echoes his wings. Cards in an arc over him (left, top, right), the name low.
Sounds: BedStars, CueStars, StarPing (Pitch climbs), StarLine.

### 8 Frost Phoenix: the hatching
Place: a cave of blue ice as high as a cathedral with a hole in its roof, dawn and green northern light come in; a nest of ice blocks and frosted boughs as big as a house, in it an egg 26 studs high. Later the glacier above. Sky 8.
Build: the egg in pieces (`loose`), the nest, the cave in few large parts, the phoenix twice: a chick with too large a head and eyes (6 studs), and grown (body, neck, head with crest, long tail in 4 pieces); its wings are `Sets.Wings(8)` at the size it needs.
Camera: an animal film: near its eye, long lens, patient; then flying beside it.
- 0 to 2: he crawls out of a narrow tunnel into the light, shivers, his breath smokes. He sees the nest.
- 2 to 6: he climbs it, wipes the frost off the shell with his sleeve; behind it an eye opens and looks at him; he falls on his seat. He comes back and lays an ear on it. It is cold and shakes. He folds his arms and his old wings round the egg and warms it.
- 6 to 8: cracks run under his hands, it bursts, ice falls from the roof.
- 8 to 9.6: out of the mist comes a chick. It sneezes frost on him. Nose to nose.
- 9.6 to 14: it beats its wings, once, twice, three times, and is larger each time; it rises through the roof, he runs, jumps, and holds on to its tail; over the glacier under the northern light, beside its eye.
- 14 to 16: it turns and dives right through him and is snow and light. White. Quiet snowfall. Its wings are on his back and still beat in its own time; one long feather sinks into his hands, he holds it to his cheek.
- 16 to 18.5: he tries them: three strokes, and at each a flower of ice shoots up from the ground and lifts a stat (Bottom).
- 18.5 to 21: last picture: he stands at the right and looks up; in the northern light its shape flies on and calls. Cards in a column at the left.
Sounds: BedIce, CuePhoenix, IceCrack, IceBurst, IceBreath, PhoenixChirp, PhoenixCry, FireWings.

### 9 Cyber Mecha: the level
Place: a level of an old jumping game that floats in a dark violet neon town: block platforms, gaps, moving steps, a crusher, big coins, three layers of town behind it that move at different speeds; at its end a gate. Sky 9.
Camera: exactly from the side, flat (Mm 110 and far away), it scrolls with him, and he moves in steps, 8 poses a second (blend 0.01), until the great leap: there the lens swings out of the flat picture, round him, and everything has depth.
- 0 to 1.4: he stands at the left and bounces in place like a figure in a game.
- 1.4 to 8: he runs, jumps, bumps a block from below: out pops a part of the wings and flies on. Moving steps. Under the crusher: he brakes, looks up, waits, slips through. At each of the four parts the picture stops for a quarter second, he blinks white, the part sits on his back (Sets.Wings(9), its parts shown one group after another).
- 8 to 10: the last gap is far too wide. He stops at the edge, looks down, looks into the lens, shrugs, takes a run and leaps. At the top of the leap time stops, the lens swings round him, the level is a deep shining town, the wings unfold panel by panel.
- 10 to 13: at full speed through the streets of that town to the gate, no longer in steps.
- 13 to 17.5: he stands on a six-sided turntable like in a choose-your-hero screen, it turns him, he looks at his wings from the front, the side, over the shoulder; the stats come one under another at the left (Left), each counted up in ticks.
- 17.5 to 20.5: last picture: low, the lights of the town run by behind him; the hero's victory hop in three stiff poses, then he shakes it off and pulls his fist in like a human. The cards stay left as in a menu, he stands right of the middle.
Sounds: BedArcade, CueArcade, ArcadeJump, ArcadeCoin, ArcadePower, ArcadeCount, ArcadeWin.

### 10 Void Raven: the haunting
Place: the ruins of a cloister in a dead wood, ash-violet mist, over the horizon a black sun with a thin burning ring. Nearly one colour, black shapes before pale mist; magenta only in eyes and wing edges. Sky 10.
Build: dead trees, broken arches, stones, the black sun and its ring, a raven of about 250 triangles whose two wings can beat (three meshes), used 60 to 90 times.
Camera: long lens, flat black shapes, slow; things stand in the picture before one sees them. Real black frames.
- 0 to 2.6: he walks through the wood, black before the black sun; his mecha wings hang, spark and go out. On a bough one raven turns its head after him.
- 2.6 to 4.4: it flies onto his arm. They look at each other. Very near its eye: he is in it, with black wings.
- 4.4 to 7: what looked like leaves on all the trees flies up. The flock circles him closer and closer, he turns with it, his arms go up, he is gone in it.
- 7 to 8.4: black. Silence. Two heartbeats. One magenta eye opens, then the other; thin lines of light draw two wings.
- 8.4 to 9.6: the flock bursts apart; he stands with the new wings wide, black, the burning ring exactly round his head and shoulders.
- 9.6 to 14.4: he is here and there: he sinks into his own shadow and steps out from behind a pillar, hangs head down under an arch, rises out of the ground close before the lens; at each place a stat comes out of the dark and he does something else with the wings (draws one round him like a cloak, looks over its edge, lets a feather burn to ash between his fingers).
- 14.4 to 17: he holds out his arms, the ravens come back and settle on his wings, the last one on his head.
- 17 to 20: last picture: from the ground, the ring behind his head, the ravens' eyes light up one after another. One card upper left, one right, one lower left; the name at the right below the middle.
Sounds: BedRavens, CueRavens, RavenCaw, RavenFlock, EyeOpen, ShadowStep, Heartbeat.

### 11 Olympian: the knighting
Place: a stair of white marble, 120 studs wide and 60 steps high, on a mountain over the clouds in evening gold; on both sides three gods of marble 120 studs high (two designs, mirrored; head, arms and body separate so that they can move); fire bowls; at the top a golden gate with the sun exactly behind it. Sky 11.
Camera: always on the middle line, perfectly even left and right, slow cranes. No hand-held, no tilt, few cuts.
- 0 to 3: from high up: a small figure at the foot of the stair, the giants' shadows lie across the steps. Trumpets. He looks up, swallows, puts his jacket straight and starts to climb.
- 3 to 6: the lens goes backwards up the stair before him; as he passes, the giants' heads turn after him. He makes himself small, waves shyly, stumbles over a step.
- 6 to 9: at the top he kneels. The greatest bends down with a golden sword and touches his left shoulder, his right shoulder: each time a ring of light; the raven wings turn to marble and crack, gold light in the cracks.
- 9 to 11.5: the third touch on his head: the stone bursts, white and golden wings unfold in one slow beat; the light runs down the stair, and all giants kneel.
- 11.5 to 16.5: he rises and turns round. Three bowls of fire light up with three trumpet calls, left, right and before him: three stats. By their light he looks at the left wing, at the right wing, and over his shoulder at the giant shadow of both on the gate.
- 16.5 to 20.5: last picture: the lens draws back down the middle line: he on top, wings wide, the giants kneeling at both sides, gold leaves in the air. One card left, one right, one low in the middle, all even; the name above. He bows with dignity, then cannot hold it and jumps.
Sounds: BedOlympus, CueOlympus, TrumpetCall (Pitch 1, 1.26, 1.5), StoneTurn, SwordTouch, MarbleCrack, FireBowl.

### 12 Astral Glass: the frozen second
Place: a round hall of glass ribs among the stars with one round window 90 studs wide in pale colours (aqua, coral, cream), the panes in a star pattern; a shining floor. Sky 12.
Build: the window in about 60 thick panes with bevelled edges that fit together (one mesh per pane or per few, `loose`), the ribs, the frame, the floor.
Camera: time stands still and the lens goes round the hanging pieces.
- 0 to 1.6: from outside he shoots like a comet towards the great window; his mirror image comes to meet him.
- 1.6 to 2.2: he hits it, and in that moment time stops: the panes hang in the air like a wave. No sound at all.
- 2.2 to 9: only he can move. He opens his guard, looks round, steps onto a pane, from pane to pane as over stones in a brook. The lens circles. He taps one, it rings and turns. He looks through a coral one. In a large one he sees himself (Twin), and there he wears wings that he does not have; he looks at his back, nothing; the image nods. He lays his fingertip on its fingertip.
- 9 to 11.5: time runs backwards: the panes rush past him to his back and build the wings; the last one clicks in.
- 11.5 to 16: three tall panes still hang, each shows him from another side; he looks along his wings, light plays over the floor, and out of each pane turns a stat.
- 16 to 17.5: time goes on: the rest falls as glitter behind him while he lands softly.
- 17.5 to 20.5: last picture: behind him the empty round window full of stars like a halo; he stands left of the middle, the cards hang at the right like three panes, each at another height and tilt; the name above.
Sounds: BedGlass, CueGlass, GlassCrash, TimeStop, GlassStep, GlassGather, TimeResume, CrystalRing.

### 13 Sandglass: the tomb
Place: a buried hall of sandstone and dark bronze, lit by shafts of amber light in which dust hangs; steps down, four falcon statues as high as houses, huge cog wheels in the walls, in the middle a sandglass
40 studs high whose sand has stopped; at the end above ground a red desert at sundown. Sky 13.
Camera: an old adventure film: slow dolly while he creeps, hand-held at his heels while he runs, one shot through the glass.
- 0 to 2.4: a stone in the ceiling moves, a rope drops, he slides down it into the light shaft, lands in a crouch, blows the dust off his hands and looks round.
- 2.4 to 5: on tiptoe between the statues; a floor plate sinks under his foot, he stands on one leg like a stork, arms out, and waits. Nothing. He breathes out. Behind him the statues' eyes light up turquoise.
- 5 to 7: in the glass lies a feather of amber. He reaches in through a gap, he has it, he grins at it. All cogs turn, the great glass turns over.
- 7 to 11.5: the hall fills with sand; he runs up the steps that slide backwards under him, past closing doors, a cog wheel rolls after him. At three doors he slips through sideways and at each a stat is stamped into the closing stone (Bottom).
- 11.5 to 13.4: the last door shuts before his nose. The sand is at his chest. He looks at the feather and turns it upside down like a sandglass. Silence: everything stops, then runs backwards: the sand flows up, the wheel rolls away, the door opens.
- 13.4 to 15.6: the backward sand streams onto his back and hardens blade by blade into the falcon wings; he shoots up through the shaft into the evening.
- 15.6 to 18.4: he hangs in the red sky before the low sun, the light falls through the amber blades; he looks through one blade like through coloured glass and his face turns gold.
- 18.4 to 21: last picture: he sits on the head of the highest statue, which looks out of the dunes, one knee up, and lets sand run from one hand into the other. The cards stand slanted in the sand at the left like signposts, the name low at the right.
Sounds: BedTomb, CueTomb, StoneRise, SandPour, CogTurn, TimeStop, TimeResume, RockDebris.

### 14 World Tree: the dance
Place: a round clearing under roots as thick as houses, at night: moss, mushrooms as tall as he is (caps that light up when struck), hanging blossoms, a still pond, some hundred small lights. Sky 14.
Camera: a music film: every cut falls on the beat of the cue (120 beats a minute, a cut each 2 to 4 beats), many views from above and straight through between leaves; it turns with him.
- 0 to 2.6: he comes home tired, his old wings hang. He drops onto a mushroom. It sounds: a deep soft drum, and lights up. He starts. He pokes it once more.
- 2.6 to 6: he tries the next one, it is higher. One light after another comes out of the leaves and bobs with him. He finds a beat: stamp, clap, both hands on the caps.
- 6 to 9: now the whole clearing plays: blossoms open and shut in time, roots lift him from cap to cap; he spins, slides on his knees through the moss, claps.
- 9 to 11.4: from above: the lights circle him in three rings, one against the other; the rings are the pattern of a moth's wing. The music holds its breath.
- 11.4 to 13: they land on his back, all at once, on the beat: the long pale green wings open like a cloak that falls; the pond shows them from below (Twin).
- 13 to 17.6: he dances with them: a turn in which the long tails fly round him, a dip to one side, a jump with a stroke that blows the petals off all branches. At the end of each figure he freezes for a beat and a stat swings down on a vine (Drop).
- 17.6 to 21: last picture: he takes a bow to the lens, deep, one wing before his chest; the lights clap (they blink). Cards hang from the branch over him at different heights, the name is low in the middle.
Sounds: BedGrove, CueGrove, MushroomDrum (Pitch: five steps), LightChirp, LeafRush, FeatherFlutter.

### 15 Starsea: the catch
Place: a small round boat on a lagoon that is as clear as air, bright noon; under it reefs, far down stars instead of a ground; a little island with one bent palm; white towers of cloud. Sky 15.
Camera: a comedy: still wide pictures, he is small in them and things happen beside him; the lens stands half in the water (above and below in one picture) and hardly moves until the pull.
- 0 to 2.8: he sits in the boat with a rod, wings folded, and is bored: chin on his hand. Behind his back something large and dark goes by under water. He does not see it.
- 2.8 to 5: a tug. He sits up. Nothing. He leans over the edge, his nose almost at the water; from below two friendly eyes as large as plates look back. He nods politely and slowly leans back.
- 5 to 9: the pull: the rod bends, the boat shoots off, he is dragged along behind it on his seat, on his belly, on his feet like a water-skier; he runs over the water, round the palm, through a flock of small fish that all look at him.
- 9 to 11: the line goes slack. Quiet. He stands in the middle of the lagoon on the water, looks down, understands, and falls in.
- 11 to 13.4: under water, no sound but bubbles: a huge round old fish with long veil fins comes up in the starlight from below, holds still before him and gives him his rod and a pearl (no manta: the arrival film of section 15 has one).
- 13.4 to 17: he bites his lip, takes the pearl; the fish folds its veil fins round him; when they open, they are his wings. Three strokes under water: each pushes a ring of bubbles and out of each a stat floats up (Float).
- 17 to 18.4: he bursts out of the sea with a curtain of drops, a rainbow in it, his arms wide.
- 18.4 to 21: last picture: he sits in the boat again with the rod, soaked, the new wings hang over both sides into the water; a tiny fish jumps into his lap, he looks into the lens. The cards bob on the water at the right like floats, the name is above in the sky.
Sounds: BedLagoon, CueLagoon, RodCreak, LineRun, WaterSplash, BubbleRise, FishCall.

### 16 First Light: the last night
It is the last pair, so this is the largest film: it holds his whole way. Not a copy of any other: every place is seen for a moment only.
Place: a black plain of cloud before the first morning, no star; far off under the edge of the world the sun as a dull red ember; a golden rope as thick as his arm that runs over the edge. Sky 16, from night to full dawn within the film.
Camera: an epic: one straight line towards the light, from very near to very far; the horizon stays level through the whole film.
- 0 to 2.4: dark. A match-like spark: his face. He holds a small flame in his hands and walks. All around only cold blue cloud.
- 2.4 to 4.6: he finds the rope, follows it with his eyes to the edge, puts it over his shoulder and pulls. It does not move. He digs his feet in. He pulls again; far off the ember lifts by a finger's breadth and sinks.
- 4.6 to 9: he falls on his knees. Then a light lands beside him: a pair of wings of paper, empty, that takes hold of the rope. Then the rainbow pair, the thunder pair, the jets, the crystals, all fifteen, one after another, each with its own sound, in a long row along the rope (`Sets.Wings(1..15)`, the far ones as simple pieces: mind the triangles).
- 9 to 12: they pull together, once, twice; at each pull a stat rises with the light over the edge (Bottom, far off and large) and the colours of the clouds change: violet, rose, gold.
- 12 to 14: the third pull: the sun comes over the edge of the world. White. Silence. All fifteen pairs dissolve into light and stream into his back.
- 14 to 17.6: the dawn runs over the plain; he stands with the largest wings of all, the long tips stream in the first wind; he turns slowly, sees them left, sees them right, and sees his own shadow, a hundred studs long, with wings.
- 17.6 to 21.5: last picture: from behind and far, he hovers before the whole sun with his wings wide, the light rays go out between his feathers; he looks back over his shoulder at us. Cards at the left in a rising line, the name above in gold.
Sounds: BedDawn, CueDawn, RopePull, HitBraam, ChoirSwell, SparkleRise, HitMagic, and one short sound of each old pair.
