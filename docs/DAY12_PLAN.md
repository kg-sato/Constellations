# Constellation Day 12 plan: more cutscenes, richer VFX

Written 2026-12-15 by the planner. Read only: nothing in the game, Studio or git was changed.
This file sits in the session scratchpad because the Write tool refused `docs/DAY12_PLAN.md` (the session runs in a git worktree). Copy it to `docs/DAY12_PLAN.md`.
Repo: `C:/Users/kgsat/Documents/Roblox/Games/Constellation`. All paths are inside it. Line numbers are at HEAD `c8c5d88` (the playtime gifts are committed there).
Owner: "Add playtime rewards, make the more cutscenes and add higher quality / more complex vfx". The playtime gifts exist. This plan covers B (cutscenes), C (VFX) and D (order of work and checks).

## 0. Read this first

### 0.1 Rules for the builder

- Main checkout only. No worktrees. Never bring Studio to the front. Use `python tools/ship.py` for sync and checks and extend it.
- No server change, no new remote, no saved key. gate0 counts 15 remotes.
- A new scene is 2.5 to 6 s long, a tap skips it from about 1 s, it only starts while `State.FlightState == "Hub"`, one plays at a time, the rest queue, stale ones are dropped.
- No strobe. A screen flash stays at 0.3 or less (`RevealUI.Flash` caps it). At most one bloom kick per 0.5 s.
- VFX upgrades are emitter settings, not per-frame code. The client script budget is 2.0 ms a frame and full pens already take 1.3 ms (`docs/DAY10_BUILD_LOG.md`). Cinematics binds its step only while a scene plays, inside `PerfStats.Wrap`.
- A particle's `Size` stops at 100 studs (`docs/DAY8_BUILD_LOG.md`). Textures are 1024 px at most.
- New FX code uses `Flight/FXKit` only. Do not refactor `RevealStage.emitterOf` or `PetVFX.emitter` today.
- Luau rules of `docs/CONTRACTS.md` section 12: token guards on every delayed call, under 200 locals a function.
- Units: seconds, studs, degrees. Camera shorthand in the beat tables: D = Distance, H = Height, L = LookHeight, F = Fov, R = Rate, O = OrbitSpeed (rad/s), all fields of `CameraController.SetCutsceneShot` (`src/client/CameraController.luau:17-34`).

### 0.2 What the brief got wrong or left out

1. The landing impact is not on screen. `CorridorVFXClient.LandingShockwave` (`src/client/CorridorVFXClient.luau:596`) and `rich.Landing` (1554-1571) have had no caller since the wake-up landing. Players see the fall into the cloud deck (`src/client/Pets/WakeReveal.luau:673-687`). V6 upgrades that.
2. A first visit to a section already has two beats: in flight (`src/client/FlightClient.luau:925-944`: hit-stop, FOV, shake, slow motion, gate shatter) and the 2.5 s card in the landing (`src/client/CutsceneClient.luau:757-781`). `src/server/Systems/FlightServer.luau:46` waits the same 2.5 s.
3. A first Mythic or Secret lands inside the longest cutscene of the game (14.15 and 15.65 s, `src/shared/Config/PetsConfig.luau:29-30`). `docs/DAY11_ROADBLOCKS.md` point 4: 40 % of play time is already the reveal.
4. `BuyWing` swaps the wings on the server before it answers (`src/server/Systems/HubServer.luau:650-672` calls `AttachWing`, line 444). The client never holds old and new wings together, so a scene cannot morph one into the other.
5. The `MergePets` answer has no `MutMod` (`HubServer.luau:842-890`). Read it from `State.Profile.OwnedPets[info.Uid]`; the snapshot is pushed before the answer.
6. `ClaimPlaytime` can answer with several gifts and up to three pets (OPEN ALL, `src/client/UI/PlaytimeScreen.luau:121`). `PetGachaServer.RollGift` sends the same `RareDrop` banner as a landing, so the banner must wait for the scene.
7. Reveal pets are deleted 70 s after the last `SpawnRevealPets` (`src/client/PetVisualController.luau:1058`). A hub scene must call `SpawnRevealPets({}, cf)` first, as `playWake` does (`CutsceneClient.luau:868-870`).
8. `RevealStage` set pieces need `Begin` (`src/client/Pets/RevealStage.luau:328`), which also builds the fall's speed lines at the world origin, the middle of the hub. B.2 adds `RevealStage.Open`.
9. `AudioController` already plays `Purchase` and `CoinGain` on these answers (`src/client/AudioController.luau:37-46` and 488). Scenes must not play them again.
10. Today's launch burst is about 210 particles: 40 from `rich.Launch` plus `PetVFX.Burst(big)` (`CorridorVFXClient.luau:565-572`: 108 star sparkles, 54 embers), added so the blast reads from the low launch camera. One camera-facing hit star does that job (V1).
11. Every sprite today is white on alpha with `LightEmission` 1. That fades into the bright day sky of sections 1 and 2. C.3 adds shaded sprites drawn with normal blending.
12. The robot fires the same HubActions from the client (`tools/gates/playtest_bot.luau:187-189`), so it will start scenes. B.2 publishes `CineState` for it.
13. `check8` (`tools/art/vfx_textures.py:980`) assumes 4x4 cells of 256 px for every `_fb` name. The 2x2 cube sheet needs its grid passed in.

### 0.3 Decisions made by the planner

| # | Decision | One reason |
|---|---|---|
| P1 | Two weights. Scene: camera, letterbox, avatar held, 3 to 5 s. Pop: 2D overlay, no camera, the window stays open, 2.4 s. | Twelve gifts a visit cannot each take the camera. |
| P2 | One hook: `HUDController.onHubResult` offers every successful action to `Cinematics.Offer`. No screen module changes. | One place. A dropped scene falls back to today's toast. |
| P3 | Reuse `RevealUI` (bars, flash, pet card, odds, tap catcher) and the `RevealStage` set pieces. New UI is one small module. | No second letterbox, card or set-piece library. |
| P4 | Reduced Motion, `AutoTest` and quick repeats (same kind within 25 s) play the brief form: no camera, no bars, the avatar stays free. `AutoSkip` does the same for scenes with a pet. | One code path serves all four. |
| P5 | No scene for a first Mythic or Secret, a sky event, or equipping owned wings. | 0.2 points 2 and 3; a server event hits players in flight. |
| P6 | Scenes play where the avatar stands. Raycasts test the camera side and the floor. No clear spot means the brief form. | The hub has props, fences and other players. No teleport, no set to build. |
| P7 | Pets in a scene are drawn at most 10 studs wide. The size ratio in a merge stays true. | A Colossal Nebula Dragon is 27 studs wide. |
| P8 | The gift box is 8 client Parts. A voxel mesh is below the cut line. | No Blender or upload on the critical path. |
| P9 | New sound keys reuse licensed ids at another pitch, as `assets/audio/PICKS.md` already does. | No sourcing run. Nobody has listened yet either way. |
| P10 | Big rings are one sharp ring sprite grown by `Size`, not a 256 px flipbook cell. | Twice the texel density at 100 studs. |
| P11 | The section card stays 2.5 s. It gets better FX, and a tap ends it from 1 s. | Server and client lengths stay in step; the owner's skip rule. |

---

## B. Cutscenes

### B.1 Which moments get one

| Moment | Verdict | Why |
|---|---|---|
| Buying new wings | Scene "Wings", 4.6 s | Five times a save, the biggest purchase (800 to 80M Stardust). Today it is a toast (`src/client/HUDController.luau:530`). |
| Merging 3 pets | Scene "Merge", 3.4 s (Giant) or 4.2 s (Colossal) | The player made it. Repeated often, so short, and brief on quick repeats. |
| Playtime gift | Pop, 2.4 s, for Stardust, Overdrive and potion. Scene "Unbox", 4.4 s, for the three pet gifts. | Nine of the twelve must not take the camera. |
| Day 7 grand reward pet | Scene "Unbox" with the gold chest | Once a week, the goal of the streak. |
| Index section complete | Scene "Index", 4.6 s | Six times a save. It is the long goal after minute 11 (roadblock report points 1 and 2). |
| Daily days 1 to 6, the three chests | the same Pop | Free once the gift Pop exists. |
| First time in a new section | keep the card in the landing; better FX; tap from 1 s (B.8) | 0.2 point 2. |
| First Mythic or Secret ever | no new scene; V7 makes that reveal richer | 0.2 point 3. |
| Server sky event starts | no camera; sky arrival FX (V10) | It reaches players in flight and in windows. A camera move would stack and trap. |
| Equipping owned wings | no scene; a 0.5 s puff (B.5) | Frequent and nothing new. |

Cost to the player: about a minute and a half in the first hour of play (5 wings, 9 pops, 3 pet gifts, a few merges, 1 or 2 sections), all of it skippable.

### B.2 The shared module

Files: `src/client/Cinematics.luau` (controller: queue, stage, skip, cleanup), `src/client/Cine/Scenes.luau` (the four scenes, one table and one function set each), `src/client/UI/CineUI.luau` (title card and Pop). `CutsceneClient` stays the landing reveal only.

```lua
Cinematics.Offer(action, info, toastText) -> boolean   -- from HUDController; true = taken and the toast is held
Cinematics.Request(kind, data, { Toast: string?, Ttl: number? }?) -> boolean
Cinematics.IsPlaying() -> boolean      Cinematics.Skip()      Cinematics.Abort()
Cinematics.Finished                    -- Signal(kind, how: "end" | "skip" | "abort" | "drop")
Cinematics.Register(kind, def)         -- def = { Weight = "Scene" | "Pop", Seconds, SkipAfter, Hold = 0.9, Reopen, Pet,
                                       --         Open(st), Beats(st), Settle(st) }
```

`Beats` yields through `st.wait`. `Settle` sets the end state at once: reward shown, pet standing, wings open. A skip stops `Beats`, runs `Settle` and shows it for `Hold` (a second tap ends it after 0.3 s). The brief form is `Settle` plus the title for 2 s. So a skip never hides what the player got.

The stage `st`, one per run: `data`; `calm`; `origin` (CFrame: the avatar's feet at the start, +Z toward the camera's ground point, +X camera right); `at(x, y, z)` (stage space to world); `t()`; `wait(s)` (false = stop now); `cue(t, fn)`; `shot(o)` (`o.Yaw` in degrees from +Z; fills `SetCutsceneShot`); `back(s)` (ease to the view before the scene); `pose(name, s)`; `wings(mode)`; `burst(name, cf, color, scale)`; `own(x)` (an Instance, a connection or a function, undone in reverse order at the end); `sfx`; `mark(name)`; and the modules `pvc`, `rs` (RevealStage), `ui` (RevealUI), `cine` (CineUI).

Token guard: every run has a token; `st.wait`, `st.cue` and every `task.delay` check it, as `cutsceneToken` does in CutsceneClient. Camera rail: a list of `st.cue(t, shot)` calls. `CameraController` already eases from one shot to the next round the focus (`CameraController.luau:219-232`) and already drops shake, orbit and FOV moves under Reduced Motion, so it needs no change.

`CineUI.Title(o)`: top centre, between the letterbox bar and 0.32 of the screen height, built like LuckBanner's `words()` (FredokaOne, thick black outline, a gradient pair a line). `Line1` slams in from 1.6 times its size, `Line2` under it, then `Chips` (icon, text, optional count from one number to another) pop in one by one.

One run:

1. Wait in the queue until the start gate is open, or drop at `Ttl` (20 s) and show the held toast.
2. `State.CineBusy = kind`, LocalPlayer attribute `CineState = kind`. Pick full or brief.
3. Scene, full: close the window the action came from (`ScreenManager.Current()`, `Close(true)`) and remember its name. Keep the camera's CFrame. Choose the camera side: start from the direction avatar to camera, try yaw +25, -25, +60, -60, 0, 180, take the first where a ray from head height to the first and the widest camera point hits nothing (ignore characters, `PetVisuals`, FX folders). Test the floor under every pet or box spot with a ray down; on a miss mirror X once. No side or no floor: brief.
4. Hold the avatar as `FlightClient.lockMove` does (`FlightClient.luau:511-533`: WalkSpeed and jump saved, set to 0) and turn it over 0.2 s. `CutsceneClient.SetHud(false)` (export the local at `CutsceneClient.luau:236`: HUD off, touch controls off, bars in). `CameraController.SetMode("Cutscene")`. `Signals.Duck:Fire(true)`. `rs.Open("Pop", calm)` then `rs.Ground()` (the dimmer on-the-ground look; harmless with no pools). `pvc.SpawnRevealPets({}, cf)`. Other players' characters and followers within 16 studs of the focus get `LocalTransparencyModifier = 1` until the end.
5. Bind one render step ("ConstellationCine", `Camera.Value - 2`, wrapped) that runs the cues and `pvc.StepReveal(dt)`; a `PreSimulation` connection applies the body pose (`BodyPose.Bind`, `Mix`, `Apply`, `Ground`; `State.BodyPosed = true`).
6. `def.Open(st)`. At `SkipAfter`: `ui.TapSkips(true)` and `ui.SetSkipVisible(true)`; `RevealUI.SkipPressed` is the skip. `def.Beats(st)` runs inside `pcall`.
7. End, whatever happened: `st.back(0.35)`, undo `own` in reverse, `ui.Hide()`, `rs.End()`, `pvc.SpawnRevealPets({}, cf)`, `BodyPose.Release`, `State.CineWings = nil`, `State.BodyPosed = nil`, camera `SetMode("Default")`, `SetHud(true)`, walk and jump back, Duck off, `CineState = ""`, `State.CineBusy = nil`, reopen the window if `def.Reopen`, `Finished:Fire`. A watchdog forces this at `Seconds + 3`. An error warns and still ends here.

| Rule | What it is |
|---|---|
| Start gate | `FlightState == "Hub"`, attribute `ActiveState == "Hub"`, alive and on the ground, no landing reveal playing, no chat box focused. A Scene that waited in the queue never closes a window: it waits for the window to close. A Pop plays over any window. |
| Brief form | `Settings.ReducedMotion`; attribute `AutoTest` set; the same kind ended under 25 s ago; `Settings.AutoSkip` and `def.Pet`; no clear side or floor. |
| Fewer Effects | Full scene, FX at half counts and no flash layers (`FXKit.play` with `reduced`). |
| Abort | FlightState leaves "Hub", `Signals.RevealStarted`, death or respawn, `Cinematics.Abort()`. Runs step 7 without `back`. |
| Queue | At most 3, in order of arrival. Gift requests merge their `Opened` lists. A newer Merge replaces a waiting one. A fourth request pushes out the oldest waiting Pop, or is refused; either way its toast shows. |
| While a Scene plays | Toasts held (`Toasts.SetHeld`, as `HUDController.luau:890`), no LuckBanner, no OfferCard, no launch card. |
| Never stack | The start gate plus the queue. A landing reveal that starts aborts the scene; a scene never starts in a reveal. |

Edits outside the new files:

- `src/client/ClientBootstrap.client.luau:57`: add `"Cinematics"` after `"CutsceneClient"` in `ORDER`.
- `HUDController.luau:571` (`onHubResult`, the `else` branch at 584-588): `local cine = ctxRef.Get("Cinematics")`; when `cine and cine.Offer(action, info, text)` is true, skip the toast. This one line is also the playtime gift hook.
- `HUDController.luau:902` (LuckBanner `CanShow`) and 947 (OfferCard `Busy`): also false or busy while `Cinematics.IsPlaying()`. On `Cinematics.Finished`: `task.delay(0.3, M.LuckBanner.Wake)`.
- `FlightClient.luau:778`: `local blocked = (modalOn or State.CineBusy ~= nil) and not autoWaiting and not autoActive`.
- `src/client/Flight/WingMotion.luau:388` (`localMode`), first line: `if State and State.CineWings then return State.CineWings end`.
- `RevealStage.luau:328`: move the first lines of `Begin` (End, folder, anchor, budget) into `M.Open(tier, reduced)`; `Begin` calls it.
- `src/client/Flight/BodyPose.luau:45-57` (the degree table): add `cheer = { Waist = V(8), Neck = V(18), LArm = V(165, 0, -22), RArm = V(165, 0, 22), LElbow = V(12), RElbow = V(12), LKnee = V(-6), RKnee = V(-6) }`.
- `src/client/UI/PetsScreen.luau:111`: `args.Select` selects that pet after the first grid refresh.

`Offer` map: `BuyWing` -> Wings; `MergePets` -> Merge; `ClaimIndexReward` -> Index; `ClaimPlaytime` -> Unbox when any opened gift has `Pet`, else Pop; `ClaimDaily` -> Unbox when `info.Pet`, else Pop; `ClaimChest` -> Pop; `EquipWing` -> the wing puff. Anything else, or FlightState not "Hub": false, and today's toast shows.

QA seam, Studio only, on the LocalPlayer: `QACine` = JSON `{"Kind": "Wings", "Data": {"Tier": 3}}` plays that scene without the server (also `"skip"` and `"abort"`); `QA_CineHold` = seconds to hold the end state for pictures; `QACineMarks` = beat times like `QARevealMarks` (`CutsceneClient.luau:729-737`). `CineState` is set on live servers too.

### B.3 The Pop (`CineUI.Pop`): gifts, daily days 1 to 6, chests

ScreenGui "CineUI", DisplayOrder 45: over the windows (40), under the letterbox (49). Scale-only layout; it must pass `UIValidate`. Tap skips from 0.5 s.

| t | What |
|---|---|
| 0.00 | A soft dim (0.35) catches taps. The picture (`icon_gift`, `icon_daily` or `icon_chest`, 0.22 of the screen height) drops in with `UITheme.pop`. Title over it: "5 MIN GIFT", "x3 GIFTS", "DAY 3", "HOURLY CHEST". `CoinGain` already plays by itself. |
| 0.20, 0.38 | Two shakes, the second bigger. |
| 0.55 | It bursts: rays behind (`UITheme.rays`), one growing ring (`vfx_ring_hd`), 24 confetti, a tint of 0.2 in the kind's colour. `RevealPop`. |
| 0.70 + 0.18 each | Reward tiles punch in, at most 4, then "+N MORE". A tile is a card in the kind's colour (`PlaytimeScreen.luau:20-25`) with its icon and a number that counts up: "+1.2K", "+25% OVERDRIVE", "x2 LUCK 3 MIN". `CoinGain` each; its `Climb` raises the pitch. |
| 1.60 | With no window open the tiles fly to their HUD place (`HUDController.GetCurrencyRows()`, the Overdrive chip, the luck chip), which pops. Under a window they shrink upward. |
| 2.40 | Gone. Each extra tile adds 0.5 s. |

A tap goes straight to the tiles, 0.4 s, then gone. Reduced Motion: no shake, confetti or flight; the tiles fade in and stay 1.5 s. Move LuckBanner's `celebrate` (`src/client/UI/LuckBanner.luau:127-171`) into `UITheme.celebrate(gui, at, color, many)` and call it from both (V9). QA: `{"Kind": "Pop", "Data": {"Title": "5 MIN GIFT", "Tiles": [...]}}`.

### B.4 Scene "Unbox": a pet out of a gift (`ClaimPlaytime`) or the day 7 chest (`ClaimDaily`)

4.4 s, skip from 1.0 s. `w` = the pet's drawn width (P7). B = `st.at(2.6 + w / 2, 0, 1.5)`: the box lands beside the avatar, a little nearer the camera.

| t | Picture | Camera | FX | Sound and UI |
|---|---|---|---|---|
| 0.00 | Window closes. Bars in. The avatar turns to B. | focus `at(1.3 + w / 4, 0, 0.7)`, yaw 20, D 15, H 4, L 2.2, F 56, R 5 | - | Title: "PLAYTIME GIFT" or "DAY 7 GRAND REWARD" |
| 0.15 to 0.50 | The box drops 14 studs onto B and bounces once (0.6 up, 0.12 s). | - | at 0.50: `Poof` (8 dust, 6 twinkles), ring 2 to 9 studs in 0.3 s, shake 0.5 / 0.2 | `BodyThud` at 0.5 |
| 0.75, 1.05, 1.30 | The box rocks 5, 8, 12 degrees. Light leaks from the lid seam: gold twice, then the pet's rarity colour, which is the tell. The avatar leans in (`greetLow`). | push in to D 11.5, F 50, R 1.2, focus to B | 6 twinkles a rock; one `vfx_glow` billboard on the seam, 1 to 3 studs | `RevealPop` 0.4 at pitch 0.9, 1.05, 1.2 |
| 1.60 | Hit-stop 0.06. The lid flies up 9 studs, spins and fades (0.5 s). The box parts shrink away (0.15 s). The pet stands on B inside the burst (`SpawnAerialPet(rp, cf, 0, { Walk = true, GroundY = y })`) and hops (`SetRevealPose(m, "hop")`). | `FovPunch(58, 0.12)` | `Unbox` burst: impact 14, 16 cubes in the box colour, 22 confetti, ring 3 to 26, 18 embers. `Flash(rarity, 0.25)`, shake 1.0 / 0.3, light pulse; a kick for Legendary and up. | by rarity: `RevealPop` (Epic at pitch 0.9), `RevealLegendary`, `RevealMythic`, `RevealSecret` |
| 1.75 | `RevealArrive(m, toCam, 2.2)`: the pet's own rarity effect behind it (its sky beam from Legendary up). | focus the pet's middle, D `1.5 * w + 8`, H 3.5, O 0.35, R 5 | (PetVFX) | `ShowOdds(pet, 0.5, 0.6)` |
| 2.30 | The avatar waves (`greetHigh`). | - | - | `HideOdds`, `ShowPet(pet, i, n)`, `RevealPop` 0.4 |
| 2.60 | The pet plays its trick (`PlayPetTrick`). | - | - | chips: the other gifts of this claim, or the day's Stardust and luck |
| 3.90 | Title and card fade (0.25 s). Bars out. | `st.back(0.35)` | - | - |
| 4.40 | End. The Gifts or Daily window reopens. | Default | | |

More pets in one claim: the next hops out 0.9 s after the one before, rarest last, at most 3. Legendary and up hold 0.8 s longer. Frame the pet in the band above the card (`RevealUI.CardTop()`, as `cardBand` does at `CutsceneClient.luau:182`). A full bag or an auto-deleted pet still shows; `ShowPet` prints the tag. Brief: the Pop with one tile a pet (its picture through `PetVisualController.CreateViewportPreview`, its name in the rarity colour). Box (P8): body 3.2 x 2.4 x 3.2, lid 3.5 x 0.7 x 3.5, two ribbon bands 0.5 wide over both, a two-block bow; anchored, no collision, built once and parked. Skins: Gift = purple `#C24BFF` with a gold ribbon; Grand = gold `#FFC93A` with a red ribbon `#EE4A5E`. QA: `{"Kind": "Unbox", "Data": {"Skin": "Gift", "Pets": [RolledPet]}}`.

### B.5 Scene "Wings": new wings bought (`BuyWing`, info `{ Tier, Name }`)

4.6 s, skip from 1.0 s.

| t | Picture | Camera | FX | Sound and UI |
|---|---|---|---|---|
| 0.00 | Window closes. Bars in. The avatar turns to the camera. `st.wings("ride")`: the new wings stay tucked behind the body. | yaw 28, D 13, H 3.4, L 3.0, F 58, R 5 | - | `Purchase` plays by itself. |
| 0.35 to 1.30 | The avatar sinks into `crouch`. A cocoon of light grows on its back. | push in to D 10.5, F 52, R 1.2; shake 0.25 / 0.9 | `rs.Implode(st.at(0, 3, -1), 7, Secondary, 0.95, toCam)`: a spiral and wisps pulled onto the back; `rs.Summon(feet, 7, Primary, 1.4)`: a turning circle under the feet; 10 twinkles a second | `Charge` |
| 1.30 | Hit-stop 0.06. `st.wings("flare")`: the wings snap wide open. Pose `cheer`. | `FovPunch(62, 0.15)`, then D 15.5, H 4.6, L 3.4, F 60, O 0.5, R 6 | `WingUnlock` burst: impact 16, ring 6 to 44 on the floor, 18 tier pieces (T2 feathers, T3 lightning sparks, T4 flame licks, T5 shards, T6 nebula puffs and stars), 24 embers, 14 confetti in the two tier colours. `FXKit.pillar` 50 studs for 1.6 s behind the avatar. `Flash(Primary, 0.25)`, kick, light pulse, shake 1.0 / 0.35. | `Fanfare`, `WingFlapBig`. Title slams in: "NEW WINGS!" over the wing name. |
| 1.60, 1.80, 2.00 | - | - | - | Chips count up: "SPEED 60 -> 100", "FLIGHT 7.5 s -> 9.8 s", "x1.5 WING POWER" (`WingsConfig.List[Tier - 1]` and `[Tier]`). |
| 2.10 | `st.wings("shake")`: two quick beats. 8 tier pieces fall. | - | - | the tier's wing sound twice (`WingFlap`; T4 `WingJet`; T5 `WingCrystal`) |
| 3.00 | `st.wings("hover")`, pose `stand`. | the orbit goes on | - | - |
| 3.90 | Title fades. Bars out. | `st.back(0.35)` | - | - |
| 4.60 | End. The window stays closed: the next thing to do is fly. | Default | | |

Tier colours: `WingsConfig.List[Tier].Colors`. Brief: the wings flare for 0.6 s, the burst at half counts, the title for 2 s. Equipping owned wings: no scene and no queue; 12 tier pieces, `shake`, one wing sound. QA: `{"Kind": "Wings", "Data": {"Tier": 3}}`.

### B.6 Scene "Merge": three pets into a bigger one (`MergePets`, info `{ Uid, SpeciesId, SizeTier }`)

3.4 s (Giant) or 4.2 s (Colossal), skip from 0.8 s. `w`, `ws` = drawn widths of the merged pet and of a source pet (P7). F = `st.at(3 + 0.6 * w, 0, 2)`. r = `0.75 * ws + 2`.

| t | Picture | Camera | FX | Sound and UI |
|---|---|---|---|---|
| 0.00 | Pets window closes. Bars in. The avatar turns to F. Three source pets appear on a triangle of radius r round F and face it (`Walk = true`). | focus F, yaw 15, D `9 + 1.3 * w`, H 4, L `0.4 * w`, F 55, R 5 | a `Poof` each at 0.10, 0.20, 0.30 | `RevealPop` at pitch 1.0, 1.12, 1.26 |
| 0.45 | The three hop and look at F. | - | - | - |
| 0.50 to 1.50 | A swirl opens over F. The pets slide round it and in (`MoveRevealPet` every frame: 1.25 turns, radius r to 0.3 r, rising `0.5 * w`). | push in to 0.8 D, F 50, R 1.2; shake 0.3 / 1.0 | `rs.Implode(F + up, 1.6 * r, color, 1.0, toCam)` and `rs.Summon(F, r, color, 1.6)` in the rarity colour | `Whirl` |
| 1.50 | Hit-stop 0.07. The three are removed inside the flash. The merged pet stands on F (`Walk = true`) and hops. | `FovPunch(60, 0.12)`, then D `8 + 1.5 * w`, O 0.4, R 6 | `MergeSlam` burst: impact `1.2 * w`, ring 4 to `3 * w` (100 at most), 16 cubes in the pet's `Colors.Primary`, 20 embers, 6 smoke, 12 confetti. `Flash(rarity, 0.3)`, shake 1.4 / 0.4, light pulse, kick. | `LandingBoom` (it pairs `LandingChime`) |
| 1.65 | - | - | - | Title: "MERGED!" over "GIANT SKY CHICK" (the size word in the colours of LuckBanner's `SIZE_WORDS`, `LuckBanner.luau:46`); chip "x4 INCOME" (`PetsConfig.Sizes[size].IncomeMult`). |
| 1.95 | The pet plays its trick. The avatar cheers. | - | `PlayRevealBurst(F + up * 0.5 * w, rarity)` | `RevealPop` 0.5 |
| 2.90 | Title fades. Bars out. | `st.back(0.35)` | - | - |
| 3.40 | End. The Pets window reopens on the new pet (`{ Select = info.Uid }`). | Default | | |

Colossal adds 0.8 s: a second, tighter pull before the slam, then `FXKit.pillar` 60 studs in the rarity colour, a second ring 0.15 s later and shake 1.8 / 0.5. Brief: the window stays open and selects the new pet as today (`PetsScreen.luau:675-683`); the burst plays at half counts beside the avatar; the title shows for 2 s. QA: `{"Kind": "Merge", "Data": {"SpeciesId": "SkyChick", "SizeTier": "Giant", "MutMod": "None"}}`.

### B.7 Scene "Index": a section's four pets all found (`ClaimIndexReward`, info `{ ZoneId, Reward, Stardust }`)

4.6 s, skip from 1.0 s. Rr = `max(7, (sum of the four widths + 4.5) / 3.14)`. The pets stand on an arc behind the avatar, so nobody blocks it. One floor miss shrinks Rr to 0.7 Rr; a second plays the brief form.

| t | Picture | Camera | FX | Sound and UI |
|---|---|---|---|---|
| 0.00 | Index window closes. Bars in. The avatar turns to the camera. | yaw 0, D `14 + Rr`, H 5, L 2.5, F 58, R 5 | `rs.Summon(feet, 0.9 * Rr, accent, 3.8)`: the section's circle turns on the floor | `WakeChime` |
| 0.50, 0.80, 1.10, 1.40 | The section's four pets appear on the arc (-60, -20, 20, 60 degrees from straight behind), least rare first, hop and look at the avatar. | slow push in, R 1 | a `Poof` and `PlayRevealBurst(pos, rarity)` each | `RevealPop` at pitch 1.0, 1.1, 1.2, 1.3 |
| 1.90 | The avatar cheers. | `FovPunch(62, 0.15)`, then D + 3, O 0.3 | `Stamp` burst over the avatar: impact 18, ring 4 to 40, 30 confetti in the zone's `Accent` and `GroundTrim`. `rs.GodRays(c, away, accent, 2.2)`, `Flash(accent, 0.25)`, shake 1.0 / 0.3, kick. | `Fanfare`. Title slams in: "BREEZE VALLEY COMPLETE!" over "4 / 4 PETS". |
| 2.30 | The four pets play their tricks, 0.15 s apart. | - | - | Chips: "+1 PEN SPACE" or "+10% SPEED", and "+1K STARDUST". |
| 4.00 | Title fades. Bars out. | `st.back(0.35)` | - | - |
| 4.60 | End. The Index reopens at that section (`{ ZoneId = id }`, `src/client/UI/IndexScreen.luau:162`). | Default | | |

Brief: the `Stamp` burst at half counts over the avatar and the title with its chips for 2 s; the window stays open. QA: `{"Kind": "Index", "Data": {"ZoneId": 1, "Reward": "Pedestal", "Stardust": 1000}}`.

### B.8 The section card in the landing (existing beat, `CutsceneClient.luau:757-781`)

Length stays `MILESTONE_SECONDS = 2.5` on both sides. Replace the two `PlayRevealBurst` calls (766-772) with the `Stamp` burst in the zone's accent plus 20 confetti. Turn `TapSkips` on for the beat and let a tap end it from 1.0 s; the header says "never skipped" today.

### B.9 Sounds

| Key | Source | Used for |
|---|---|---|
| `Fanfare` (new) | `EventStart`'s id 9040476898 at pitch 0.94, volume 0.85 (2.6 s) | wings, index complete |
| `Charge` (new) | `OverdriveStart`'s id 9116411685 at pitch 1.2, volume 0.6 | the wing cocoon |
| `Whirl` (new) | `DiveWhoosh`'s id 9113080773 at pitch 1.3, volume 0.6 | the merge pull |
| `LandingBoom`, `BodyThud`, `RevealPop`, `CoinGain`, `WakeChime` | existing | slam, box landing, rocks and pops, tiles, the index circle |
| `RevealLegendary`, `RevealMythic`, `RevealSecret` | existing | the unboxed pet's rarity |
| `WingFlap`, `WingFlapBig`, `WingJet`, `WingCrystal` | existing | wing beats in the wings scene |
| `Purchase`, `CoinGain` on the answer; `UIClose` as the window closes | existing, automatic | leave to `AudioController` and `ScreenManager` |

The bars slide without a sound, as in the landing. Add the three rows to `assets/audio/PICKS.md`. `python tools/check_sound_lengths.py` must still pass.

### B.10 Checks for B

- `python tools/cine_probe.py` (new, modelled on `tools/wake_probe.py`). Per scene: full run; tap at 1.1 s; abort by an `AutoTest` launch; abort by death; Reduced Motion; three requests at once; a request with another window open; a request during a flight (must become the toast). After each: `CineState == ""`, `CameraType` Custom, HUD gui enabled, touch controls on, WalkSpeed 28, no `AerialFX`, nothing in `PetVisuals.Reveal`, no visible CineUI frame, bars out, no hidden body part, no `FxKick` off neutral, joints back with the Animator.
- `python tools/cine_clip.py <tag> [case ...] [dev=pc_16x9] [step=0.25] [film=1]` (new, modelled on `tools/reveal_clip.py`): a clip and a contact sheet per case in `qa/cine/`, the marks and the console errors in `qa/cine/<tag>.json`. Lengths must be within 0.2 s of the tables. Run each scene on `pc_16x9` and `phone_20x9`.
- `tools/ship.py`: step `"cine": (["cine_clip.py", TAG, "film=0"], "errors 0", None, False)` and the flag `--cine`.
- `tools/gates/playtest_bot.luau`: wait while `CineState ~= ""` and count that time as watching. A 10 minute run must end with no script error.

---

## C. Higher quality VFX

### C.1 Kit changes (`src/client/Flight/FXKit.luau`)

1. `Spec.grid` (2, 4 or 8; default 4) and `book = "pick"`: one random still frame per particle (Loop mode, frame rate 0, start random). Lines 196-205.
2. `Spec.inward = true` sets `ShapeInOut` to Inward, for pull-in effects.
3. `FXKit.Global = FXKit.budget(900, 300)`: one bucket for the corridor, the scenes and the hub; `CorridorVFXClient.luau:1486` uses it. `FXKit.DeviceScale` is 1 on PC and 0.7 on touch devices; `FXKit.play` multiplies its counts by it.
4. `FXKit.calm(State)`: true for Reduced Motion or Fewer Effects, the test that `CorridorVFXClient.luau:96` and `src/client/Flight/HubAmbience.luau:78` each write by hand.
5. `FXKit.kick(strength, seconds, color)`: a short bloom and colour lift. It tweens the world bloom (`Lighting.ConstellationBloom`, intensity 0.4) up by `0.5 * strength` and a client ColorCorrectionEffect "FxKick" (brightness `+0.06 * strength`, saturation `+0.15 * strength`) and back. Ignored within 0.5 s of the last one and when calm. It never touches `ConstellationColorCorrection`, `RevealGrade` or `EventTint`.
6. `FXKit.pulse(pos, color, range, seconds)`: one of two pooled PointLights without shadows, brightness 3 to 0. Not when calm.
7. `FXKit.pillar(cf, color, length, width, seconds)`: one pooled Beam (`vfx_beam_soft`, scrolling) that narrows and fades.
8. `FXKit.recipe`: named layers, so every module builds bursts from the same parts: `impact(size)`, `ring(from, to, seconds)`, `cubes(n, speed)`, `confetti(n)`, `stars(n)`, `embers(n, speed)`, `smoke(n, size)`, `twinkles(n)`. The bursts in B and C.4 are lists of these.
9. Studio only: `FXKit.take` writes the most particles emitted in any one second to the LocalPlayer attribute `QAFxPeak`.

### C.2 Budget (PC counts; phones x 0.7; Fewer Effects halves them and drops flash layers)

| Effect | Today | Day 12 |
|---|---|---|
| Launch, one shot | about 210 | 80, or 96 on a Perfect, plus 1 beam and 1 light |
| Ring / pickup | 22 / 26 | 32 (42 in a chain) / 34 |
| Section gate | 86 | 81, or 101 on a first visit |
| Speed lines, ribbons, specks, alive at top speed | about 84 | about 84; up to 105 for 0.6 s after a ring |
| Wing tips of the own wings, alive | about 28 | about 32; up to 54 for 0.6 s after a ring |
| Stall puff / cloud punch / wake-up shake | about 30 / none / none | 25 / 31 / 14 |
| Reveal burst | 60 or 120, inside 220 / 420 a play | the same caps |
| Modifier aura, one pet, alive | up to 26 at any distance | up to 33 near, 13 mid, 0 far |
| Scene burst | none | 90 at most each, two in any 0.5 s, plus RevealStage's 950 a scene |
| Bucket | 900 a second, 300 at once, corridor only | the same bucket for everything in FXKit |

Also: at most 6 particles wider than 40 studs alive, 2 pulse lights, one kick per 0.5 s.

### C.3 Textures (`python tools/art/vfx_textures.py --day12`, a copy of `day8()` at line 1008; `python tools/ship.py --vfx` uploads)

| Name | Size and grid | Used for | How to draw |
|---|---|---|---|
| `vfx_impact_fb` | 1024, 4x4, OneShot | the toon hit star of every impact | Per frame t: a 9-point star with tips of uneven length (seeded), outer radius `0.25 + 0.67 * easeOut(t)`, inner radius 0.45 of it, a firm edge (1.5 px smoothstep). Luminance 1 in the middle, 0.7 at the rim. From t 0.35 a hole grows from the middle (`0.9 * R * ((t - 0.35) / 0.65) ^ 0.8`), so the last frames are tips flying out. Alpha `(1 - t) ^ 0.6`. `flipbook8`, ss 3. |
| `vfx_confetti_fb` | 1024, 4x4, Loop, start random | paper in every celebration, 3D and UI | One rounded strip, 0.62 x 0.26 of the cell. Frame i: the short side scaled by `abs(cos(pi * i / 8))`, never under 0.08, and the strip tilted `12 * sin(2 * pi * i / 16)` degrees. Luminance 1 on the front half turn, 0.62 on the back; a thin light line on one long edge. |
| `vfx_cubes_fb` | 512, 2x2, `book = "pick"` | voxel chunks: gift box, gate, merge, Rare and Epic bursts | Four cubes from four angles (yaw 15, 40, 65, 30; the last rolled 20). Three faces as flat polygons: top 1.0, left 0.78, right 0.56; edges 0.4 and 1.5 px wide. Each fills 70 % of its cell. |
| `vfx_ring_hd` | 512 sprite | every ring grown by `Size`; UI rings | A lead edge at radius 0.86, 0.018 wide, luminance 1. A softer body 0.06 wide just inside it, broken by 24 lumps of fbm (plus or minus 18 %). A faint haze inside, gone by radius 0.55. |
| `vfx_star5` | 256 sprite | gold stars that read on a bright sky | A five-point star with rounded tips, a 2 px edge at luminance 0.45, a highlight arc top left. |
| `vfx_trail_soft` (redraw) | 256x64 to 512x128 | wing trails | The same strip, the inner line half as wide and sharper, five specks that fade along U (seeded). |
| `vfx_flame_fb` (redraw) | 1024, 4x4 | tier 4 trail, Solar aura | The same frames with a firmer core edge. Day 8 found it soft at small sizes. |

Cubes, confetti and star5 carry their own shading: emit them with `light = 0` (normal blending), so they read on the day sky (0.2 point 11). Give `check8` the grid per name (0.2 point 13). Sheet and GIFs go to `qa/vfx_day12/`. Texture memory grows by about 14 MB at most (two 1024 sheets, two 512, small ones); the Day 7 and 8 set is about 43 MB (uncompressed estimate). No mesh is needed. Below the cut line: `GiftBox` and `GiftLid` from `tools/art/hub_decor.py`, installed by `tools/hub_props_swap.py`, with the Parts as the fallback.

### C.4 The ten effects

**V1 Launch** (`CorridorVFXClient.LaunchFlash` 511-594, `rich.Launch` 1572-1585, `FlightClient.onLaunchConfirmed` 1262-1279).
Now: a 0.12 s Highlight on the pad, two flat flipbook rings (72 and 50 studs), 14 dust, 8 wisps, 16 embers, then about 170 star and ember specks. Hit-stop 0.06 s and an FOV squash. No shake, no light.
New, in phases:
- Gather (FlightState "Launching", until the server confirms): 12 wisps pulled in to the feet from a 9 stud disc, in the power colour (cyan, gold, magenta: `FlightClient.luau:252-256`).
- Contact (t 0): `impact(22)`, white to the power colour, a flash layer. `ring(8, 76, 0.4)` pale gold on the deck; `ring(6, 54, 0.6)` cyan 0.06 s later. `pulse` range 34 for 0.3 s. `kick(0.35, 0.25)`. `CameraShake` 0.9 / 0.3 right after the hit-stop.
- Column (t 0 to 0.35): a `pillar` 46 studs along `CorridorMath.DIR`, width 7 to 1, and 10 speed lines along it (speed 120 to 180).
- Debris (to t 1.0): the 14 dust and 16 embers of today, plus 10 `cubes` in the pad colour with gravity -70.
- Afterglow (t 0.1 to 1.6): 5 `smoke` low on the deck, 10 `twinkles` rising.
- Perfect timing: one more white ring 0.12 s later, 12 gold `stars`, and each holo ring at s 9, 19 and 29 fires one `ring` as the flyer passes (0.05, 0.12, 0.2 s).
Remove the `PetVFX.Burst` call (565-572). Calm: rings and dust at half, nothing else.

**V2 Rings and pickups** (`rich.CollectRing` / `CollectPickup` 1491-1505, `onPickup` 730-748, `idleFx` 241-290, `FlightClient.collect` 856-872).
Now: a camera-facing pop of a flare, 2 twinkle blooms, one small flipbook ring, 12 or 16 embers and 6 glitter. Nothing answers in the camera, the trails or the speed lines.
New:
- Ring: a `ring` in the ring's own plane (`CorridorMath.frameAt(S, Ox, Oy) * CFrame.Angles(math.rad(90), 0, 0)`, as the gate does at line 502) from 2 to 3.3 ring radii in 0.28 s, gold to white. 10 speed lines shot forward along `DIR`. The embers, twinkles and flare of today. `FovPunch(fov + 4, 0.1)`. `State.Boost = os.clock()`, which V3 and V4 read for 0.6 s.
- Chain: from the third ring inside 2.5 s the burst plays at scale 1.3, white-hot. `RingChime` already climbs in pitch.
- Pickup: today's pop plus 6 to 8 pieces of its section: feathers (1), rainbow twinkles (2), lightning sparks (3), flame licks (4), shards and snowflakes (5), a nebula puff and `stars` (6).
- Idle: the rim twinkles drop from 12 to 8 a second; one slow `ring` breath (life 1.2 s, alpha 0.75) makes a ring read from farther away.

**V3 Speed lines and the boost** (`CorridorVFXClient.luau:1008-1078` and `step` 807-838).
Now: 4 line emitters at 8 to 40 a second each, 3 ribbon emitters, 3 speck emitters above 150 studs a second, all white-blue, from four points.
New: 8 line emitters on a ring of radius 15 round the view with the same total rate, so the lines close in from every side. Above half speed the lines take 25 % of the section's accent (set on `ZoneEntered`, not per frame). For 0.6 s after a ring: double rate and one burst of 20 lines. Above 85 % of top speed: one `ring` (30 to 90 studs, alpha 0.8) 60 studs ahead every 0.9 s, which the flyer bursts through. All of it sits in the existing `step`: two more comparisons, no allocation.

**V4 Wing trails** (`WingMotion.rigOf`, `src/client/Flight/WingMotion.luau:84-198`).
Now: per top outer tip one Trail (0.22 s, 16 studs at most), 18 twinkles a second and 3 feathers a second, in the wing's glow colour. Every tier sheds feathers.
New: a second, wider afterglow Trail on the own wings (0.45 s, 30 studs at most, 1.8 times the width, the tier's `Colors.Trail`, the redrawn strip). One tier emitter per tip at 3 to 5 a second in place of the feather on tiers 2 to 6 (the tier from the wearer's `EquippedWingTier`): rainbow twinkles and petals (2), random lightning sparks (3), flame licks backward (4, beside the existing Thrust), shard glints and snowflakes (5), nebula puffs and `stars` (6). For 0.6 s after a ring both trails widen by 1.6 and the twinkles double. Other players beyond 60 studs keep today's trail and twinkles only.

**V5 Section gate** (`rich.Gate` 1506-1525, `gateShatter` 480-507).
Now: two flat flipbook rings at one spot, 26 flat shards, 40 embers, 12 twinkles, a flare, 5 smoke.
New: a ring train in place of the two rings: three `ring`s at StartS + 45, + 75, + 105 (0, 0.08, 0.16 s later; 100, 84, 68 studs; the zone's accent to white), so the flyer threads them. 14 `cubes` in the accent and 16 shards. 30 embers. On a first visit also a `kick`, a light pulse and 20 `confetti` in the zone's two colours.

**V6 Stall, fall and cloud punch** (`onRunEnded` 712-721; `WakeReveal.luau:673-687` and the cue at 575-578).
Now: an orange copy of the pickup pop at the stall. The fall has speed lines and a rising cloud deck. Nothing marks the body going through the deck; the picture just fades to the haze colour from 2.75 s.
New: at the stall 14 pieces of the wing tier, 8 embers and 3 `smoke`: the wings give out. At `Fall - 0.45` (2.55 s) the cloud punch: 8 `smoke` (14 to 26 studs, the section's `Fog` colour), 12 dust, one `ring` in the deck's plane (10 to 60) and 10 speed lines upward. At the wake-up's wing shake (3.72 s): 8 dust and 6 feathers off the wings.

**V7 Reveal bursts by rarity** (`src/client/Pets/PetVFX.luau`: `Play` 517-625, `richBurst` 139-195, `Burst` 629-637).
Now: every rarity is white star sparkles, a fireball flipbook, embers, a flipbook ring and rays; the rarer ones add a sky beam, a halo and orbiting motes.
New, inside the same caps, each in place of part of the star sparkles:
- Common and Uncommon: `impact(6 * k)` and 8 `confetti` in the rarity colour.
- Rare: 10 `cubes`, and the floor ring becomes a `ring` (radius `5.5 * k`).
- Epic: 14 `cubes`, 12 `confetti`, a second `ring` 0.15 s later.
- Legendary: a gold `impact`, 16 gold `stars`, a light pulse.
- Mythic: 14 lightning sparks round the pet and a double `ring`.
- Secret: 24 `stars` and `confetti` in the four prism colours of `RevealStage.luau:81`, and a `kick`.
Rule: every burst keeps one shaded, normally blended layer, so it reads on a bright sky. No beat changes length.

**V8 Modifier auras** (`PetVFX.Aura` 651-689, `AURA` 641-648; `PetVisualController.applyMutation` 256-314).
Now: all six modifiers use the same spark sprite; only colour and rate differ (8 to 18 a second, 1.2 to 3 big twinkles a second, a light on the rare ones). The emitters run at any distance.
New: one own layer per modifier at 6 a second or fewer, from existing textures. Golden: falling gold `stars` and a twinkle glint. Rainbow: bubbles and a `ring` on the ground whose ColorSequence runs through the rainbow over its 2 s life. Cosmic: nebula puffs and orbiting star4. Solar: flame licks rising and embers. Storm: random lightning arcs (0.18 s) and raindrops. Eclipse: dark wisps (`light = 0`) and a violet rune ring on the ground. Distance: the pen's LOD (`posePen`, `PetVisualController.luau:1588`) turns the layers on and off: near (lod 0) everything, mid (lod 1) the base aura at half rate, far (lod 2) nothing; lights only near. That also cuts today's cost.

**V9 UI bursts** (`LuckBanner.celebrate`, `src/client/UI/LuckBanner.luau:127-171`).
Now: only the player's own luck banner has a tint, one 256 px ring and 20 or 34 plain squares falling. Purchases and claims have a toast and nothing else.
New: `UITheme.celebrate(gui, at, color, many)` used by the banner, the Pop and a small version (10 papers) on `BuyLevel` at the tapped button. Papers are ImageLabels cut from `vfx_confetti_fb` cells (`ImageRectOffset`, one random frame each, two tones) with 6 `vfx_star5`; the ring uses `vfx_ring_hd`. One celebration at a time, 34 papers at most. Reduced Motion: none, as today.

**V10 Hub and sky event** (`HubAmbience.luau`; `src/client/Flight/EventSky.luau:360`).
Now: plaza motes and twinkles, station sparkles, a ring pulse on the pad. A sky event swaps the sky behind an exposure dip; the banner and `EventStart` announce it.
New: when a sky event starts and the player is in the hub, with no camera move: a `kick` in the event's colour, six god-ray Beams (built once in HubAmbience) fanning from the sky's hero direction (-Z, 25 degrees up) for 3 s, and 30 slow pieces falling over the plaza for 6 s (Solar embers, Storm raindrops, Eclipse violet wisps). When the player can afford the next wings (the test at `HUDController.luau:515`), the Wing Shop gets a slow floor `ring` in that tier's colour: go here. Both are emitters switched from signals, off when calm.

### C.5 Checks for C

- Textures: the script prints "all borders clean"; compare `qa/vfx_day12/` by eye with the chunky burst in `References/J_Announcements/snipe_reveal_timeline_epic.jpg` (the frame at +6.9 s).
- Flight: `python tools/flight_clip.py d12_flight 1 2 3 4 5 6` (strips per tier: launch, rings, trails), `python tools/ship.py --flight`, `python tools/flight_feel.py calm`. Read `QAFxPeak`, `PerfClientAvgMs` and `PerfClientP95Ms` after a flight in step 2 (the baseline) and again after step 7: the peak must stay well under the bucket's limit (300 at once plus 900 a second), the script time must not rise, and all of it goes in the build log.
- Reveals: `python tools/reveal_time.py d12` must match `qa/reveal_time/ship_1215.json`; `python tools/wake_probe.py`; `python tools/reveal_clip.py d12 common rare epic legendary mythic secret zone=1`, then `zone=6`: bright sky and dark sky.
- Auras: `python tools/pets_perf.py 80` with a new option `aura=Cosmic` (calls `PetVFX.Aura` on the clones): 60 fps as on Day 8.
- UI: `python tools/ui_shots.py d12_ui --dev pc_16x9,phone_20x9 banner:CosmicLion:Giant:Golden:5000:own`; a sky event started with `EventServer.StartMajor("Solar", 60)` from a `server:` step.
- Compare every capture with its reference and list concrete defects. No scores.

---

## D. Order of work

### D.1 Steps

| # | Step | Main files | Checks | Done when |
|---|---|---|---|---|
| 1 | Textures | `tools/art/vfx_textures.py`, `assets/textures/vfx/` | the script's border check; `python tools/ship.py --vfx --no-smoke` | 5 new names and 2 redraws have ids in `src/shared/UI/UIAssetIds.luau`; the sheet is checked by eye |
| 2 | Kit (C.1) | `FXKit.luau`, `CorridorVFXClient.luau:96` and 1486, `HubAmbience.luau:78` | `python tools/ship.py --flight`; baseline `QAFxPeak` and script time | the flight looks as on Day 11; 0 errors; the baseline is written down |
| 3 | Cinematics core with a test scene (bars in, 1 s, out) | `Cinematics.luau`, `Cine/Scenes.luau`, `UI/CineUI.luau`, the edits listed in B.2, `tools/cine_clip.py`, `tools/cine_probe.py`, `tools/ship.py` | `python tools/cine_probe.py`; `python tools/ship.py --sweep --leak --cine` | every probe case leaves nothing behind |
| 4 | Pop for gifts, daily, chests | `CineUI.luau`, `UITheme.celebrate`, the `Offer` map | `cine_clip.py` on PC and phone; menu sweep (UIValidate); robot 5 min | lengths match B.3; the window stays open under it; tiles readable on the phone |
| 5 | Unbox | `Scenes.luau` | `cine_clip.py` with Rare, Epic, Legendary and three pets; `cine_probe.py` | lengths match B.4; the pet is never cut by the card on the phone |
| 6 | Wings | `Scenes.luau`, `WingMotion.luau:388`, `BodyPose.luau` | `cine_clip.py` tiers 2 to 6; `cine_probe.py` | lengths match B.5; wings tucked, then open, on every tier |
| 7 | Flight VFX: V1 to V4 | `CorridorVFXClient.luau`, `FlightClient.luau`, `WingMotion.luau` | C.5 flight line | budget and script time hold; strips checked against Day 11's |
| 8 | Merge | `Scenes.luau`, `PetsScreen.luau:111` | `cine_clip.py` Giant and Colossal, a Colossal Nebula Dragon; `cine_probe.py` | lengths match B.6; the window reopens on the new pet |
| 9 | Index | `Scenes.luau` | `cine_clip.py` sections 1 and 6; `cine_probe.py` | lengths match B.7; all four pets in frame on the phone |
| 10 | V5, V6 and the section card (B.8) | `CorridorVFXClient.luau`, `WakeReveal.luau`, `CutsceneClient.luau:757-781` | C.5 reveals line; `python tools/reveal_check.py Milestone` | reveal lengths unchanged; the card ends on a tap from 1 s |
| 11 | V7 and V8 | `PetVFX.luau`, `PetVisualController.luau` | C.5 reveals and auras lines; `python tools/pets_probe.py` | every rarity reads on the section 1 sky; 80 pets hold 60 fps |
| 12 | V9 and V10 | `UITheme.luau`, `LuckBanner.luau`, `HubAmbience.luau` | C.5 UI line; `python tools/hub_probe.py` | pictures on PC and phone checked |
| 13 | Close | `docs/DAY12_BUILD_LOG.md`, `docs/CONTRACTS.md` | `python tools/ship.py --vfx --hud --reveal --flight --leak --cine --sweep --save`; robot 10 min; `python tools/check_sound_lengths.py` | all ok; committed; the place saved |

Order: 1 before 2, 2 before everything else, 3 before 4, 5, 6, 8 and 9. Cut line: steps 1 to 7 are the day. Steps 8 to 12 follow in that order as time allows; 13 always runs.

### D.2 New names for `docs/CONTRACTS.md`

- Client controller `Cinematics` (API in B.2), `Cine/Scenes`, `UI/CineUI` (`Mount`, `Title`, `HideTitle`, `Pop`, `Hide`).
- `State.CineBusy` (kind or nil), `State.CineWings` (a WingMotion mode or nil), `State.Boost` (os.clock of the last ring).
- LocalPlayer attributes: `CineState` (live), and Studio only `QACine`, `QA_CineHold`, `QACineMarks`, `QAFxPeak`.
- `RevealStage.Open(tier, reduced)`, `CutsceneClient.SetHud(on)`, `UITheme.celebrate`, body pose `cheer`, `PetsScreen` argument `Select`.
- `FXKit`: `Spec.grid`, `Spec.inward`, `book = "pick"`, `Global`, `DeviceScale`, `calm`, `kick`, `pulse`, `pillar`, `recipe`.
- Sound keys `Fanfare`, `Charge`, `Whirl`. Textures `vfx_impact_fb`, `vfx_confetti_fb`, `vfx_cubes_fb`, `vfx_ring_hd`, `vfx_star5`.

### D.3 What the owner must judge by eye and ear

- Every sound: the three new keys, and Day 11's, which nobody has heard either.
- Whether 4.6 s feels right for wings and for a finished section, and whether brief merges on quick repeats feel fair.
- Whether the gift Pop is enough, or every gift should get the box in the world (the Unbox scene can take any gift).
- Flash, shake and bloom strength on a real phone.
- Whether "Skip Pet Reveals" should become "Skip Cutscenes" and cover wings and index too.

### D.4 Not verified by the planner

- Nothing was run in Studio. Every number in the beat tables is a first value to film and tune.
- The 100 stud particle cap and the Highlight cap come from the build logs and code comments, not from a test today.
- The texture memory figures are an uncompressed estimate.
- Whether the engine thins `Emit` counts further at low graphics levels.
- Whether `State.CineWings = "shake"` plays its two beats outside a landing: the mode table is shared, but only the wake-up has used it.
- The hand-back to the default camera: it should resume near the old view because the avatar has not moved.
- The `cheer` pose angles on R6, and `ScreenManager.Close(true)` then `Open` inside one second.
