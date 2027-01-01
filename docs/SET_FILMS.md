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
Loops: BedStorm BedSky BedTemple BedVoid RainLoop EmbersLoop. Each film's own are listed with its story; a film has one Bed and no music of its own (since 2027-01-01, docs/SOUND_MIX.md: the tune that plays goes on; where a story below names a Cue, it is gone).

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
	local def, old = WingsConfig.List[tier], WingsConfig.List[w.Data.Worn or tier - 1] -- tiers may be skipped
	local K, me, FX = if w.Short then SHORT else WHOLE, w.Me, w.FX
	w.K, w.def = K, def
	w.old = Sets.Wings(old.Tier, w.Folder) -- the pair he comes in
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
  PantheonDome, PantheonColonnade, SkyTemple, TempleIsle, RuinPillar and 68 more; FilmSets: FarPeak FarTemple FarWings HallBay HallColumn HallGate HallPlinth HallRotunda. All names and sizes: `qa/lab/models.txt`.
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
| 2 | Rainbow | The lake | the colours come back | SetsRainbow, Rainbow, wing_sets_rainbow.py |
| 3 | Thunderbolt | The tower | a storm that he wakes | SetsThunder, Thunder, wing_sets_thunder.py |
| 4 | Aero Jet | The deck | a machine puts him together | SetsJets, Jets, wing_sets_jets.py |
| 5 | Lunar Crystal | The seed | he wakes a star of crystal | SetsMoon, Moon, wing_sets_moon.py |
| 6 | Galaxy Starlight | The drawing | a small star lights the sky for him | SetsStars, Stars, wing_sets_stars.py |
| 7 | Magma Core | The forge | a giant smith | SetsForge (stays as it is) |
| 8 | Frost Phoenix | The hatching | a friendship | SetsPhoenix, Phoenix, wing_sets_phoenix.py |
| 9 | Cyber Mecha | The level | a sleeping town of an old video game | SetsArcade, Arcade, wing_sets_arcade.py |
| 10 | Void Raven | The black sun | dark and strange | SetsRavens, Ravens, wing_sets_ravens.py |
| 11 | Olympian | The knighting | a ceremony | SetsOlympus, Olympus, wing_sets_olympus.py |
| 12 | Astral Glass | The window | silent, slow, glass | SetsGlass, Glass, wing_sets_glass.py |
| 13 | Sandglass | The tomb | a treasure hunter's narrow escape | SetsTomb, Tomb, wing_sets_tomb.py |
| 14 | World Tree | The blossom | a wood that wakes under his hand | SetsGrove, Grove, wing_sets_grove.py |
| 15 | Starsea | The catch | a silly fishing trip | SetsLagoon, Lagoon, wing_sets_lagoon.py |
| 16 | First Light | The last night | he sets the sun on fire | SetsDawn, Dawn, wing_sets_dawn.py |

### 2 Rainbow: the lake
New on 2026-12-28 after the template (WING_FILM_TEMPLATE.md): one place, six pictures, 11.4 s; the rain roof, the ride down the valley, the ski jump, the flight over the pool and the mirror image are gone.
Place: a round lake with stepping stones between two waterfalls, after the rain, in the look of section 2 (docs/FILM_KIT.md): shores, falls and lollipops out of cubes, its own walls (`CumulusWall`) all round. All of it is slate at first; in the water stands a stepped rainbow of seven bands, 84 studs high (`RainbowBands`: each band in five heights, so that a colour can climb it), that has lost its colours. Sky 2, turned so that its painted rainbow is out of the picture; the grade's saturation -0.5 until the colours are back.
- 0 to 1.5: he shoots off the end of the slide with both arms up and splashes onto the first stone.
- 1.5 to 3.3: three hops from stone to stone, a harp note each; the whole grey arch before him.
- 3.3 to 4.6: a drop that goes through all colours hangs over the middle stone; he pokes it with one finger.
- 4.6 to 6: it flies apart to both feet of the arch; the seven colours climb it one after the other, each with its note, walls, shores, lollipops and water get theirs, flowers spring up, the sun comes.
- 6 to 7.9: seven ribbons leave the bands and run onto his back, the wings grow out of them.
- 7.9 to 11.4: one beat, and he hangs in the opening of the arch; cards, name.
The short cut (6 s) begins at the drop. Sounds: BedSky, CueRainbow, SurfRide, WaterSplash, HarpNote.

### 3 Thunderbolt: the tower
New on 2026-12-28 after the template: one place, six pictures, 11.4 s; the hunt, the caught bolt, the dashes from rod to rod, the plunge and the last little spark are gone.
Place: a cliff over a black sea in the look of section 3: basalt plates with studs and mossy columns (two `ThunderSpire` against each other), at its end a crown of seven stepped pillars with iron heads, 86 studs high (`ThunderRod`, six round a higher one), a wreath of storm clouds round its top, the section's own spires (`StormWall`) all round. The seams in all of it are dark until the tower burns. Mauve, night blue and white-blue. Sky 3.
- 0 to 1.5: a gust throws him onto the rock, head over heels; one knee, one arm before his face.
- 1.5 to 3.3: he leans into the wind, the rainbow wings blown back; the dark tower before him.
- 3.3 to 4.6: a small bolt sticks in the stone and still glows; he touches it and his hand jumps back.
- 4.6 to 6: it leaps to the first rod, from rod to rod, and out of their heads into the clouds, and stays there: a burning tree. The whole place grows brighter with it, once.
- 6 to 7.9: lightning draws his wings on his back in three strokes (`ThunderSkyWing`, made small), then the real ones stand there.
- 7.9 to 11.4: one beat, and he hangs before the burning tower; cards, name.
Nothing blinks: every light goes on once and stays. The short cut begins at the small bolt. Sounds: BedStorm, CueThunder, StormGust, CloudCrackle, HitThunder1, BoltStrike.

### 4 Aero Jet: the deck
New on 2026-12-28 after the template: one place, six pictures, 11.4 s; the runway, the tower, the tests, the countdown, the catapult, the fall and the flight with the toy jets are gone.
Place: a round deck of the station in section 4, high over the blue world (`JetsTable`, hull plates with studs, blue cells, rings of lamps), the station's own walls (`OrbitHull`) all round, the ringed planet of sky 4 behind it. On it four robot arms out of cubes and panels (hands 33 to 36 studs up when they stand). Orange, white and navy, one red button.
- 0 to 1.5: he rides up through the deck on a round lift, his hands on his hips.
- 1.5 to 3.3: he marches along a line of lamps that light up before him, the four arms asleep with their hands on the floor.
- 3.3 to 4.6: he presses the large red button with his flat hand.
- 4.6 to 6: the rings of lamps light up from the middle to the rim, a light runs round it both ways, the arms stand up like petals and bend over him.
- 6 to 7.9: they hold out the parts of his wings and bolt them on: the pack, one wing, the other.
- 7.9 to 11.4: one beat, and he hangs between the open hands, the ringed planet behind them; cards, name.
The short cut begins at the button. Sounds: BedHangar, CueJets, RobotArm, ClampLock, CountBeep, TurbineSpool.

### 5 Lunar Crystal: the seed
Made anew on 2026-12-28 after [WING_FILM_TEMPLATE.md](WING_FILM_TEMPLATE.md) (owner: "Follow that same prototype / timing scheme for the rest"): one place, six pictures, 11.4 s and the clouds before it. The great bud that closed over him, the pane before his face, the likenesses in hollow crystals and the leap on the rim are gone.
Place: a crater of the moon in the look of section 5: its own crater walls all round, a floor of studded plates with stepped cracks, all out of cubes (docs/FILM_KIT.md); at its end a closed crystal bud 48 studs high, behind that the huge blue planet, a ball of cubes. The light and haze of section 5, sky 5.
- 0 to 1.5: he sinks down without weight, turns once and lands.
- 1.5 to 3.3: two long slow leaps towards the bud, small in the whole crater.
- 3.3 to 4.6: his hand comes down on the point of a small crystal; it lights up. (Its place is measured from his hand, so it fits every avatar.)
- 4.6 to 6: light runs from it through the cracks of the ground, crystals rise all round, and the bud opens like a star.
- 6 to 7.9: eight of its crystals fly to his back, a note each up a scale; with each the wings grow.
- 7.9 to 11.4: one beat, and he hangs before planet and star; cards left, name low right.
The short cut (6 s) begins at the small crystal. Sounds: BedMoon, CueMoon (its peak is the beat of the new wings), MoonStep, CrystalRing, CrystalGrow, CrystalPing (Pitch climbs).

### 6 Galaxy Starlight: the drawing
Made anew on 2026-12-28 after [WING_FILM_TEMPLATE.md](WING_FILM_TEMPLATE.md): one place, six pictures, 11.4 s and the clouds before it. The chase from star to star, the cord in his hand, the sky's wings that beat and shut over him, the view from above and the small planet are gone.
Place: a ravine under the stars in the look of section 6 (docs/FILM_KIT.md): terraces of violet star rock with pale ledges and a gold edge (`StarsLand`), the section's crags (`NebulaCrag`) on both sides; over its end, 190 studs wide, a drawing of a pair of wings: 27 stars and the lines between them, all out. Light of section 6, but Sky 4, turned: the section's own is full of painted gold lines that would be read as part of the drawing.
- 0 to 1.5: he floats in head down, wakes, turns over and lands on a star stone.
- 1.5 to 3.3: from stone to stone, his arms out as on a beam; each lights up while he stands on it, one note higher each.
- 3.3 to 4.6: nose to nose with the small star; it bumps him and laughs at us.
- 4.6 to 6: it flies to the heart of the drawing and along one wing, a spark along the other: line by line all of it turns to gold.
- 6 to 7.9: a likeness of the drawing comes down onto his back, star by star, and fills with galaxy.
- 7.9 to 11.4: one beat, and he hangs before the golden drawing of his own wings, the small star beside him; cards left, name low right.
The short cut (6 s) begins nose to nose. Sounds: BedStars, CueStars (its peak is the beat), StarPing (Pitch climbs), StarLine, GlideShimmer.

### 7 Magma Core: the one blow
Recut on 2026-12-28 after the Sandglass film (docs/WING_FILM_TEMPLATE.md): one place, six pictures, 11.4 s. The flight in, the giants round the altar, the three blows, the wings as large as a house and the looks over the shoulder are gone. It is also the film of a pair without one of its own.
Place: a gorge between the lava cliffs of section 7 (its own wall model, violet in the shade, orange seams), in it a lake of lava with rafts of crust; three stepped arches carry the chain; an anvil as long as a street, behind it the stone smith, 70 studs high from the hips, a furnace in his chest; behind him a stepped gate full of fire. Sky 7, light of section 7. Models: `tools/art/wing_sets_forge.py`, the smith in `film_figures.py`.
- 0 to 1.5: he rides down on the hook of a chain, one foot in it, one hand on it.
- 1.5 to 3.3: along the edge of the anvil, his arms out like on a rope, the smith asleep at its end.
- 3.3 to 4.6: on one knee before a piece of ore that glows; he touches it, it is hot.
- 4.6 to 6: the smith's eyes light up, his furnace burns, he lifts the hammer and strikes once; he has leapt away and has both hands on his head.
- 6 to 7.9: sparks and lava stream onto his back and cool to the wings, the smith takes the hammer onto his shoulder.
- 7.9 to 11.4: one beat, and he hangs before the smith's face.
The short cut (6 s) begins at the ore. Sounds: BedForge, CueForge (its peak is the beat of the new wings), ChainRattle, StoneRise, HitMetal, MoltenPour.

### 8 Frost Phoenix: the hatching
Recut on 2026-12-28 after the Sandglass film: one place, six pictures, 11.4 s. The chick, the hug with the old wings, the ride, the glacier and the flowers with the stats are gone.
Place: a floor of studded floes between the glaciers of section 8 (its own wall model, lamps on their ring road), Saturn and the stars above; a stepped tunnel; a nest of cubes and in it an egg of cubes, 38 studs high, with a round pane, white before the dark sky. One warm yellow: the light in the egg. Sky 8, light of section 8. Models: `tools/art/wing_sets_phoenix.py`, the bird in `film_figures.py`.
- 0 to 1.5: he shoots out of a tunnel on his seat, his arms in the air.
- 1.5 to 3.3: cold, his arms round himself, up to the egg.
- 3.3 to 4.6: beside the pane, his warm hand flat on the ice; behind it an eye opens and looks at him, a warm light goes on.
- 4.6 to 6: the egg bursts, the grown phoenix stands up out of it with wide wings and cries; the burst throws him down onto the snow.
- 6 to 7.9: its feathers of ice stream onto his back.
- 7.9 to 11.4: one beat, and he hangs before the bird, which looks at us.
The short cut (6 s) begins at the pane. Sounds: BedIce, CuePhoenix, CrystalRing, IceCrack, IceBurst, PhoenixCry.

### 9 Cyber Mecha: the level
Anew on 2026-12-27 after the template (`WING_FILM_TEMPLATE.md`): one place, six pictures, 11.4 s; the flat run from the side in steps of eight a second, the crusher, the great leap, the flight down the avenue, the table that turns and the score bar are gone.
Place: a town like an old jumping game, asleep at night, in the look of section 9: towers of hull with ledges, buttresses and windows, behind them the section's own walls (`MothershipHull`); only the edges of the studded blocks shine in mint and pink. At its end a gate of two rings of six sides in steps of cubes, 80 studs high. Sky and light of section 9, the sun behind the lens that looks at the gate.
- 0 to 1.5: he jumps out of a pipe of three hexagons and lands on the first block.
- 1.5 to 3.3: three hops, from block to block, he small, the dark gate before him.
- 3.3 to 4.6: over him hangs the one hexagon that shines; he jumps and knocks against it with his fist from below.
- 4.6 to 6: the houses light up row by row, away from him; the gate shines and its two rings begin to turn against each other.
- 6 to 7.9: plates of six sides fly out of the gate, and his wings click on in four steps, each larger, each with a higher note.
- 7.9 to 11.4: one beat, and he hangs in the middle of the turning rings; cards at the left, the name low at the right.
Sounds: BedArcade, CueArcade, ArcadeJump, ArcadeCoin, ArcadePower, CogTurn.

### 10 Void Raven: the black sun
Anew on 2026-12-27 after the template: one place, six pictures, 11.4 s; the raven on his head, the flock that closes over him, the black with the eyes, the giant wings and the places where he is here and there are gone.
Place: a road of studded plates between dead trees of cubes, in the look of section 10: on both sides the section's own walls full of windows (`AccretionWall`), violet haze; at its end a broken cloister in steps and behind it a sun of cubes, nearly black, 64 studs wide. Magenta only in eyes, feather and ring.
- 0 to 1.5: he steps out of the mist and stops.
- 1.5 to 3.3: he goes on towards the sun, small; one raven after another on the boughs turns after him and opens its eyes.
- 3.3 to 4.6: one with a tuft sits on a stump, bows and holds a black feather with a shining quill out to him; he takes it.
- 4.6 to 6: all ravens fly up and circle the sun; its ring begins to burn, the mist turns violet.
- 6 to 7.9: ten of them fly into his back and become his wings.
- 7.9 to 11.4: one beat, and he hangs before the black sun, the burning ring and the circling ravens round him; cards at the left, the name low at the right.
Sounds: BedRavens, CueRavens, RavenCaw, RavenFlock, EyeOpen, ShadowStep, FeatherFlutter, FireWings.

### 11 Olympian: the knighting
Recut on 2026-12-27 after WING_FILM_TEMPLATE.md: one place, six pictures, 11.4 s and the clouds before it; the stair, the trip on the last step, the two touches of the sword, the wings of stone and the bow at the end are gone.
Place: the white and gold hall of the gods over the clouds, a red carpet from an open golden door to the greatest king, three smaller kings on each side. Sky 11. Since 28 December in the look of section 11: cubes, studs, its light and haze, its own mountain (OlympusCliff) behind the columns.
- 0 to 1.5: he walks out of the light of the door, looks up and stands still.
- 1.5 to 3.3: down the carpet between the six kings, he small, the greatest at its end with his sword on its point.
- 3.3 to 4.6: he kneels and lays his hand on the point of the sword; light runs up the blade.
- 4.6 to 6: the eyes of all kings light up, four bowls of fire flare, the sun in the floor shines, the greatest bows.
- 6 to 7.9: he faces us; light and gold leaf stream onto his back and grow into the wings.
- 7.9 to 11.4: one beat, and he hangs before the face of the king; the cards come one by one at the left, the name low at the right.
The short cut (6 s) begins with his hand on the sword. Sounds: BedOlympus, CueOlympus (its peak is the beat of the new wings), SwordTouch, StoneTurn, TrumpetCall, FireBowl.

### 12 Astral Glass: the window
Recut on 2026-12-27 after WING_FILM_TEMPLATE.md: one place, six pictures, 11.4 s and the clouds before it; the crash, the frozen splinters, the walk over the panes, the time that runs back and the three numbered panes are gone.
Place: a round hall of glass ribs over the clouds with one round window 90 studs wide at its end, whole and standing on the floor, its light on the glass floor; a few loose panes hang in the hall. Sky 12. Since 28 December the ribs and the floor are cubes with studs and the colonnades of section 12 (PantheonColonnade) stand round the hall, in its light and haze; the window is as it was.
- 0 to 1.5: he glides in on a ray of coloured light, standing, and lands softly.
- 1.5 to 3.3: over the glass floor between the hanging panes, he small, the whole window before him.
- 3.3 to 4.6: before a loose pane, without the pair he came in; his likeness in it has wings and lays its finger to his (Actor:Twin), a ring runs over the glass.
- 4.6 to 6: without a sound the window comes apart; its 57 panes hang in the air and turn slowly.
- 6 to 7.9: he faces us; the nine panes from its middle fly to his back, set themselves together one after the other and are his wings.
- 7.9 to 11.4: one beat, and he hangs before the open window; the cards come one by one at the left, the name low at the right.
The short cut (6 s) begins at the loose pane. Sounds: BedGlass, CueGlass (its peak is the beat of the new wings), GlassStep, CrystalRing, GlassGather (its last click is the last pane), WingCrystal.

### 13 Sandglass: the tomb
Recut on 2026-12-27 (owner: "Should be 10 - 15 sec max, change the cutscene to be more basic"): one place, six pictures, 11.4 s and the clouds before it; the run up the stairs, the doors, the rising sand and the desert are gone.
Place: a buried hall of sandstone and dark bronze, lit by shafts of amber light in which dust hangs; four falcon statues as high as houses, huge cog wheels in the walls, at its end a sandglass 40 studs high whose sand has stopped. Sky 13. Since 28 December its stone, statues, wheels and the frame of the glass are cubes, the walls in the layers of section 13; light, glass, sand and feather are as they were.
- 0 to 1.5: he slides down a rope with the light through the roof and lands in a crouch.
- 1.5 to 3.3: on tiptoe between the statues, he small in the whole hall.
- 3.3 to 4.6: in the glass stands a feather of amber; he reaches in and has it.
- 4.6 to 6: the statues' eyes light up, all wheels turn, the great glass turns over; he leaps off it onto the floor.
- 6 to 7.9: its sand streams onto his back and hardens blade by blade into the wings.
- 7.9 to 11.4: one beat, and he hangs high in the hall before the glass; the cards come one by one at the left, the name low at the right.
The short cut (6 s) begins at the feather. Sounds: BedTomb, CueTomb (its peak is the beat of the new wings), CogTurn, SandPour, CrystalRing.

### 14 World Tree: the blossom
Anew on 2026-12-27 after the template: one place, six pictures, 11.4 s; the dance on the beat, the roots that carried him, the rings of light with the moth, the view from above and the bow are gone.
Place: a clearing between the trunks of section 14 (`TrunkWall`, with their moss, lanterns and blue mushrooms), all in cubes: moss in studded plates, mushrooms in steps round a pond; on the trunk at its end a closed blossom as high as a house. Sky and light of section 14.
- 0 to 1.5: he drops from a root onto a mushroom's cap and bounces once.
- 1.5 to 3.3: three hops from cap to cap over the pond, a drum under each; each cap lights up. The green bud hangs over the clearing.
- 3.3 to 4.6: he touches a bud as small as his hand: it nods, turns gold and opens.
- 4.6 to 6: the great one does the same: gold runs up the veins of the trunk, it bends down to him and opens six petals, all mushrooms light up, lights rise out of the moss.
- 6 to 7.9: twigs and leaves grow out of his back like a shoot.
- 7.9 to 11.4: one beat, and he hangs before the heart of the open blossom; cards at the left, the name low at the right.
Build: both blossoms are `GroveFlower`, six petals of cubes; the gold is `GroveVeins`, steps of light laid onto the front of the wall itself (after a change of `TrunkWall` build it again). Sounds: BedGrove, CueGrove, MushroomDrum (Pitch), LightChirp, LeafRush, SparkleRise.

### 15 Starsea: the sleeper in the reef
Recut on 2026-12-28 after the Sandglass film: one place, six pictures, 11.4 s. The boat, the rod, the ride on the rope, the island, the old fish in a hat and the rainbow are gone.
Place: a basin under water, lilac rock in steps with sand on the edges, stars instead of a ground, round it the reef walls of section 15 (its own wall model); shafts of sun; reefs with staghorn corals of cubes; under a great arch of red coral lies a giant 80 studs long that has slept so long that corals grow on its back. Sky 15, light of section 15. Models: `tools/art/wing_sets_lagoon.py`, the giant and the fish in `film_figures.py`.
- 0 to 1.5: he dives in head first through a ring of bubbles.
- 1.5 to 3.3: he swims, small, small fish after him, to the arch and the sleeper.
- 3.3 to 4.6: he touches the tip of its nose; beside him an eye as large as he is opens.
- 4.6 to 6: the reef and all its stars light up, the giant lifts its fins like wings; the water carries him back.
- 6 to 7.9: water and small sea stars stream onto his back.
- 7.9 to 11.4: one beat, and he hangs before the giant, which rises after him.
The short cut (6 s) begins at the nose. Sounds: BedLagoon, CueLagoon, WaterSplash, BubbleRise, FishCall.

### 16 First Light: the last night
Made anew on 2026-12-28 after [WING_FILM_TEMPLATE.md](WING_FILM_TEMPLATE.md): one place, six pictures, 11.4 s and the clouds before it. The golden rope, the fifteen old pairs that pull with him, the three hauls, his long shadow and the look over his shoulder are gone.
Place: the pearl plain of section 16 (docs/FILM_KIT.md) in the last night, long slabs with gold lips between the section's towers (`RadiantWall`); in a slot of the plain, as large as a hill, the sun, a disc out of cubes, dark and cold. The models wear the section's daylight; the film lays the night over them (PLAIN, DISC, LAMPS) and takes it off, so the morning is the section's own look and sky (Sky 16).
- 0 to 1.5: a small flame between his hands lights his face; with it he sinks down through the night.
- 1.5 to 3.3: he carries it over the plain, small before the dark sun.
- 3.3 to 4.6: he sets the flame to the sun's face, half turned to us.
- 4.6 to 6: the sun catches fire and rises; violet, rose and then daylight run over the plain towards us.
- 6 to 7.9: eight rays reach from the sun for his back and become the wings.
- 7.9 to 11.4: one beat, and he hangs before the whole sun; cards left, name low right.
The short cut (6 s) begins with the flame at the sun. Sounds: BedDawn, CueDawn (its peak is the beat), FireBowl, FireWings, SparkleRise.
