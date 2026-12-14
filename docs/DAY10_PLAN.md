# Constellation Day 10 plan

Written 2026-12-14 by the planner. Read only: nothing in the game, Studio or git was changed.
Repo: `C:/Users/kgsat/Documents/Roblox/Games/Constellation` (HEAD `95c673e`). All paths below are inside it.
Brief: `DAY10_BRIEF.md` in the scratchpad. The owner's eight answers in it are final.

## 0. Read this first

### 0.1 Rules for the builder

- Work in the main checkout only. No worktrees. Never bring Studio to the front.
- Use `python tools/ship.py` for sync and checks. Extend it. Do not write a per-day install script.
- Every new motion needs a calm version for `State.Settings.ReducedMotion`. Each section says what it is.
- Limits that stay: world parts at most 2,500 (2,172 now). Flight triangles must not rise. One MeshPart at most 20,000 triangles. Pay, wing costs, pet odds and income stay as they are. No saved key is renamed.
- No strobe. Blinks are soft. The screen flash stays at strength 0.3 or less (`RevealUI.Flash`).
- Angles in this plan are in degrees unless a code block says radians. Times are in seconds.
- "u" means a layout unit: a fraction of the gui height (the kit's rule, `UITheme.metrics`, `src/shared/UI/UITheme.luau:566`).

### 0.2 What the brief got wrong or left out

1. Pet installer. `tools/art/pet_install.py` is the Day 2 generate_mesh installer. Sculpted pets go in with `python tools/stud_pets_swap.py --sculpt [Id ...]` (`tools/stud_pets_swap.py:7`). `ship.py --pets` already calls it (`tools/ship.py:34`).
2. Side menu tiles. They are already the same size in layout: `Sidebar.Layout` gives every cell `s x s` (`src/client/UI/Sidebar.luau:161-183`). They look unequal because `UITheme.Flags.IconPlates = false` draws bare icons with different outlines (`UITheme.luau:330`). The fix is a tile plate, not a layout change.
3. Number of pets. A landing can roll up to 4 pets today, not 3: `MultiPetTier` 2 after section 5 (`src/shared/Config/ZonesConfig.luau:95`), plus 2 from the MultiPet pass (`src/shared/Config/ShopConfig.luau:32`). The code allows up to 6 (`src/server/Systems/PetGachaServer.luau:207-208`, `MAX_MULTI_PET_TIER = 4` at line 39). The cutscene needs a 4-pet layout and a safe rule for 5 and 6.
4. Pedestal pose rate. Pedestal pets are not posed at 15 Hz. 16 of them are posed per frame in turn, inside 120 studs (`PEDESTAL_PER_FRAME`, `PEDESTAL_RANGE`, `src/client/PetVisualController.luau:83-84`). 15 Hz is the Rainbow colour step.
5. Header colours already exist but are dead. `HUDController` passes a header key per screen (`src/client/HUDController.luau:37-45`) and `UITheme.header` exists (`UITheme.luau:402`), but `ScreenManager.Open` never uses either (`src/client/UI/ScreenManager.luau:175-262`).
6. Overdrive in flight. The charge only changes at landing. The in-flight bar shows a fixed number unless Overdrive is running.
7. Reference colours. I measured `References/H_Snipe_UI/grid.jpg` again. The Shop header runs #F3A607 (left) to #F5CF3E (right). The magenta header is #BE00C6 to #C245CF. The "new gun" popup header is magenta (#BF1ECF), not blue. Panel bodies are #0F1014 to #1E2320, darker than the brief's #202020.
8. Other players in flight. Limb poses are written to `Motor6D.Transform`, which does not replicate. Today other players fly as stiff boards. Section G fixes it.
9. Fall cover. The Day 3 cloud sea is 242 to 342 studs under the corridor line (`src/server/WorldBuilder/Corridor.luau:918-950`). A 3 second fall covers about 128 studs. It never reaches the sea, so the cutscene needs its own cloud deck (section I).
10. Far sets and lights. Day 2 measured that spot lights at a far stage show only 3 to 4 seconds after the camera cuts there (old `CutsceneClient`, commit `2654b5e`, lines 57-58). The wake-up sets must not depend on local lights.
11. Environment note. The planner was started inside a git worktree (`.claude/worktrees/charming-payne-21237a`). The planner did not create it and wrote nothing in it. The project rule says no worktrees, so the main chat may want to remove it.

### 0.3 Decisions made by the planner (each is repeated where it applies)

| # | Decision | One reason |
|---|---|---|
| P1 | Change the shared kit, not each screen. | 7 screens follow from about 12 kit edits. |
| P2 | Stamina bar is a projected ScreenGui element, not a BillboardGui. | It can be clamped, audited by the HUD area check, and keeps one size. |
| P3 | Bar stays on the right of the character. No side flip. | Measured: its centre never passes x 0.75 on any screen shape. |
| P4 | Wing beat is added after the springs, not through them. | The springs cut a 2 Hz uneven beat to a soft wobble. |
| P5 | `Pedestal_<k>` parts stay as invisible data carriers at "nest" spots. | No server, save, remote or tool rename. |
| P6 | Pen wander is a pure function of server time and a seed. | Every client shows the same walk without new network traffic. |
| P7 | Limbs come from moving shape calls into new parts. No re-sculpt. | Rest pose, size, footprint and seat height stay the same. |
| P8 | Twelve four-legged pets get two segments per leg. Others get one. | Knees read at close range in the cutscene. Small pets do not need them. |
| P9 | Wake-up sets are built on the client from library assets, on top of the Day 9 `LandingGround` isle. | No world part budget, no streaming, proven ground. |
| P10 | The real character moves to the set (existing `SetHold`), not a clone. | Wings, poses and the view of other players keep working. |
| P11 | New reveal is `PetsConfig.RevealStyle = "Wake"`. "Ground" and "Aerial" stay. | The brief asks for a switch back to the old reveal. |
| P12 | Pets start behind the head. The character turns round to them while standing up. | The camera keeps the pets' faces in view. |
| P13 | With Reduced Motion on, pen pets sit at their nests and do not wander. | Matches today's rule: the pet stands still. |

---

## A. Bright UI theme

Goal: the look of `References/H_Snipe_UI/grid.jpg`. Saturated header bar. White title with a thick black outline. Red square X inside the header. Thick black panel border. Near-black body almost covered by bright cards. Solid lime buttons with a darker lower edge. Equal dark side tiles.

Decided by planner (P1): edit the kit. Reason: every screen already builds from `UITheme` and `ScreenKit`.

### A.1 Colour tokens (`src/shared/UI/UITheme.luau:23-41`)

Keep every name. Change the values. Call sites follow by themselves.

| Token | Day 9 | Day 10 | Used for |
|---|---|---|---|
| `Charcoal` | #141B2E | #1B1C22 | default frame colour, coach pill, arrival pill |
| `CharcoalDeep` | #0E1424 | #101116 | bar tracks, wells, row bodies |
| `CharcoalLight` | #1E2843 | #2B2D36 | dark chips, toggle off track |
| `Navy` | #0E1424 | #15161B | panel body bottom |
| `NavyTop` | #18223F | #1E1F25 | panel body top |
| `Edge` | #6E8CFF | #000000 | every old glow edge is now the black outline |
| `Ink` | #0A0F24 | #000000 | default stroke colour (`UITheme.stroke`, line 129) |
| `Locked` | #181A22 | #3A3B44 | locked cards |

Add: `Silver = #C8C8D0`, `RowLine = #F2F0F2`, `Slate = #333B52` (the reference's "Packs" pill).
Leave: `White`, `Cash`, `Cyan`, `Gold`, `EquippedLime`, `Plum`, `Timing`.

### A.2 Gradients (`UITheme.luau:44-61`), top then bottom

| Key | Day 10 | Measured from |
|---|---|---|
| `Lime` | #9BFE29, #4FE614 | buy button: #9BFE29 top, #54FF0E middle, #56DD1F low |
| `Gold` | #F9BD2E, #E9A01A | price and EQUIP BEST: #F7B530 to #E29013 |
| `Sky` | #6CC9EB, #3695E8 | PICK UP |
| `Red` | #EE4A5E, #C21F3F | SELL and the X |
| `Slate` | #55545C, #46444F | EQUIPPED #4A4853 |
| `Ghost` | #3A3D4B, #2C2E39 | quiet tab on the dark track |
| `Purple` | #C682FA, #9B4FE6 | popup picture tile |
| `HeaderMagenta` | #C83FD4, #B800C0 | Gun Shop and My Baddies header |
| `HeaderCyan` | #56C4F2, #2F8FE6 | - |
| `HeaderBlue` | #3FA2FF, #1E7CF5 | - |
| new `HeaderGold` | #F3A607, #F8D020 | Shop header |
| new `HeaderPurple` | #A45CF0, #7A2FE0 | - |
| new `HeaderRed` | #F0506A, #C21F3F | - |
| new `CardSilver` | #DAD9E0, #B1B0B8 | Common card #D6D5DB to #B1B0B6 |
| new `CardLime` | #9AFF7B, #62DE50 | Uncommon card |
| new `CardSky` | #7CC4FA, #3D7BEA | blue picture tile |
| new `CardPurple` | #C98BFB, #9B4FE6 | - |
| new `CardGold` | #FFD23F, #F39A0A | orange card #F08E05 to #F7B82F |
| new `CardPink` | #FF8AD0, #E0389F | - |
| new `CardGreen` | #2CE949, #43FF50 | cash card |

`Cyan`, `Orange`, `Pink`, `Card`, `Luck` stay.
Header gradients run left to right (rotation 0) in the new header. Only `UITheme.header` reads them.

### A.3 Kit functions that change

`UITheme.luau`:

1. `UITheme.label` (line 201): default stroke `o.Stroke or 0.06` becomes `0.08`. Colour is `Ink`, now black.
2. `UITheme.LIP` (line 304): 0.84 becomes 0.86.
3. `UITheme.candyButton` (line 334):
   - Outline colour `UITheme.shade(pair[2], -0.7)` becomes `UITheme.Colors.Black`. `o.Stroke or 0.06` becomes `0.07`.
   - `UITheme.gloss(b, 0.3)` becomes `0.22`. Label stroke `o.TextStroke or 0.08` becomes `0.1`.
   - New option `o.Tile == true`: the dark see-through tile for the side menu. Set it before `pressFx` runs, because `pressFx` reads the resting `BackgroundTransparency` once (`src/shared/UI/UIMotion.luau:58`). With `Tile`: do not add the candy gradient, set `BackgroundColor3 = Black`, `BackgroundTransparency = 0.45`, black stroke 0.055, corner 0.2, no gloss. Do not set the `Candy` attribute (no gradient to slide).
4. `UITheme.panel` (line 379):
   - `Transparency = 0.04` becomes `0`.
   - `UITheme.corner(p, o.Corner or 0.04)` becomes `0.022` (about 9 px on a 520 px high panel, as measured).
   - Stroke: `math.min(o.Stroke or 0.006, 0.006)` with `Edge` at 0.15 becomes `math.min(o.Stroke or 0.01, 0.012)`, colour `Black`, transparency 0.
   - Pattern alpha `o.PatternAlpha or 0.07` becomes `0.03`.
5. `UITheme.header(panel, text, kind, heightScale)` (line 402). Same arguments. New body:
   - `bar`: size `(1, h)`, position `(0.5, h / 2)`, `UITheme.gradient(bar, pair, 0)`, corner `0.022 / h` (same pixel radius as the panel), no stroke.
   - `Foot`: a frame over the lower half of the bar, size `(1, 0.5)`, position `(0.5, 0.75)`, same gradient at rotation 0, no corner. It squares the bottom corners.
   - `Rule`: a black frame, size `(1, 0.06)`, position `(0.5, 1)`. The line under the header.
   - Stripes tile at alpha 0.08.
   - `Title`: `UITheme.label`, left aligned, white, size `(0.62, 0.66)`, position `(0.035 + 0.31, 0.5)`, stroke 0.1. No gradient, no tilt.
6. `UITheme.closeX` (line 1016): corner 0.24 becomes 0.2. Nothing else.
7. `UITheme.toggle` (line 963): the "on" track `Color3.fromRGB(24, 92, 34)` becomes `Color3.fromHex("#1F8A2E")`.
8. `UITheme.pill`, `UITheme.progressBar`, `UITheme.frame`: no code change. They read the tokens.

`src/client/UI/ScreenManager.luau`:

9. Line 30: `DIM_COLOR = Color3.fromRGB(4, 8, 20)` becomes `Color3.fromRGB(0, 0, 0)`.
10. `ScreenManager.Open` (lines 175-262):
    - Move the `panelHpx` line (226) up, right after `panelSize`.
    - `local hh = if mt.Touch then math.max(HEADER_H, 52 / math.max(panelHpx, 1)) else HEADER_H`. A short phone gets a 52 px header so a 48 px X fits inside it.
    - Backing slab (line 204): colour black, `back.Rotation = 0`, position `(0.5, 0.512)`. It reads as the panel's thick bottom edge.
    - After the panel: `UITheme.header(panel, def.Title or string.upper(name), def.Header or "HeaderBlue", hh)`.
    - Delete the floating title block (lines 216-222): the label, its white-to-cyan gradient, its stroke colour and its shadow text.
    - Close X (lines 226-240): side `xs = if mt.Touch then math.max(0.78 * hh, 48 / panelHpx) else 0.78 * hh`. Holder size `(xs / PANEL_ASPECT, xs)`. Position `(1 - (xs / 2 + 0.11 * hh) / PANEL_ASPECT, hh / 2)`. `holder.Rotation = 0`.
    - Body (line 242) and `api.Dims` (248-249): use `hh` in place of `HEADER_H`.
11. `PLACEHOLDERS` already carry `Header`. No change.

`src/client/UI/ScreenKit.luau`:

12. `Kit.card` (line 266) gains `o.Tone`. With no `Tone` and no `Color` the tone is "Silver".

    | Tone | Look |
    |---|---|
    | Silver, Lime, Sky, Purple, Gold, Pink, Green | gradient `Card<Tone>`, black stroke `math.min(o.Stroke or 0.025, 0.03)`, no inner shade |
    | Row | body `CharcoalDeep`, stroke `RowLine` 0.02 (the white-outlined rows of "My Baddies") |
    | Well | body `CharcoalDeep`, no stroke, inner shade kept |
    | (explicit `Color`) | gradient `shade(Color, 0.12)` to `Color`, black stroke |

13. `Kit.tabs` (line 380): track colour `C.Navy` at 0.1 becomes `C.Slate` at 0. Edge stroke black, transparency 0. Remove the `glow.Color` recolour in `t.Set`. The active tab is `Lime`, the others `Ghost`.
14. `Kit.overlay` (line 787): the card becomes `Kit.card(dim, { Tone = "Row", ... })`. Replace the title text with `UITheme.header(card, o.Title, o.Header or "HeaderBlue", 0.2)`. The old title sat at y 0.04 to 0.22, so callers' layouts still fit. `Kit.confirm` (line 825) follows.
15. `Kit.rarityFill` (line 550): `shade(c, -0.3)` becomes `shade(c, -0.12)`. Rarity cells get brighter.

`src/client/UI/Sidebar.luau`:

16. `makeButton` (lines 53-89): call `UITheme.candyButton(cell, { ..., Tile = true })` and drop `Bare = true` and the `Kind`. Delete the `Spec` highlight and the shadow. Icon: size `(0.70, 0.56)`, position `(0.5, 0.37)`, the same box for all six. Label: size `(0.9, 0.26)`, position `(0.5, 0.82)`, stroke 0.1. Badge stays.
17. `Sidebar.Layout` (161-183): no change. Desktop tile 0.066 u in 2 columns. Touch tile `0.075 * mt.M` in 3 columns (46 px or more). Every tile is `s x s` on both.
18. Settings rows (lines 259-261): colour `CharcoalDeep`, stroke `RowLine` 0.02, transparency 0.

`UITheme.Flags.IconPlates` stays false. Currency rows and the Overdrive button stay bare, as in the reference.

### A.4 Header colour per screen (`src/client/HUDController.luau:37-45` and line 826)

| Screen | Now | Day 10 | Why |
|---|---|---|---|
| Shop | HeaderMagenta | HeaderGold | the reference Shop |
| Wings | HeaderMagenta | HeaderMagenta | the reference Gun Shop |
| Pets | HeaderCyan | HeaderMagenta | the reference My Baddies |
| Index | HeaderCyan | HeaderCyan | matches its sky-blue side tile icon |
| Daily | HeaderBlue | HeaderBlue | - |
| Odds | HeaderBlue | HeaderPurple | Luck is purple everywhere in the HUD |
| AutoDelete | HeaderMagenta | HeaderRed | it deletes things |
| Settings | HeaderBlue | HeaderBlue | - |
| popups (`Kit.overlay`) | none | HeaderBlue unless the caller gives one | - |

Decided by planner: Wings and Pets share magenta. Reason: the reference does, and the title tells them apart. One word in `SCREENS` changes it.

### A.5 Hard-coded dark colours that must go

| File and line | Now | Change to |
|---|---|---|
| `UI/DailyScreen.luau:119` | `Kit.card(... Color = C.CharcoalDeep)` | `Tone = "Silver"`. The screen then sets today to `CardGold` and claimed days to `CardLime`. |
| `UI/DailyScreen.luau:54` | `C.Edge` stroke | keep the call, it is black now |
| `UI/IndexScreen.luau:23` | `REWARD_GREEN = (22, 70, 34)` | `Color3.fromHex("#2CE949")` |
| `UI/IndexScreen.luau:123, 141` | `Color = C.CharcoalDeep` | `Tone = "Row"` |
| `UI/OddsScreen.luau:97` | `Color = C.CharcoalDeep` | `Tone = "Well"` |
| `UI/OddsScreen.luau:107` | `Color = C.CharcoalDeep` | `Tone = "Row"` |
| `UI/OddsScreen.luau:179, 218` | `Color = C.Charcoal` | `Tone = "Row"` |
| `UI/PetsScreen.luau:133` | `Color = C.CharcoalDeep` | `Tone = "Well"` |
| `UI/PetsScreen.luau:205` | `Color = C.Charcoal` | `Tone = "Row"` |
| `UI/PetsScreen.luau:319` | pill `Color = C.CharcoalDeep` | `Kind = "Slate"` |
| `UI/PetsScreen.luau:598` | `C.NavyTop, C.Navy` | `C.CharcoalLight, C.Charcoal` |
| `UI/WingShopScreen.luau:48` | `shade(pair[2], -0.45)` | `shade(pair[2], -0.12)` |
| `UI/LaunchUI.luau:251` | `Color3.fromRGB(8, 14, 34)` | `C.CharcoalDeep` |
| `UI/LaunchUI.luau:279, 281` | text `(200, 210, 230)` | `C.White` |
| `UI/Sidebar.luau:259-261` | see A.3 item 18 | - |
| `UI/ScreenManager.luau:30, 204, 218, 221` | see A.3 items 9 and 10 | - |
| `UI/RevealUI.luau:116` | card body `C.Charcoal` | rarity gradient set in `ShowPet`: `shade(rarityColor, 0.25)` to `shade(rarityColor, -0.15)` |
| `UI/RevealUI.luau:150-153` | chips `C.CharcoalLight` | Stardust chip `CardGreen`, Wing Power chip `CardSky`, others `CardSilver` |
| `UI/RevealUI.luau:186-190` | ladder gems `C.Charcoal` | `C.CharcoalLight` |
| `UI/RevealUI.luau:302` | bars `(4, 5, 12)` | `Color3.new(0, 0, 0)` |

These follow the tokens with no edit: `OfferCard.luau:91`, `LaunchUI.luau:203, 206`, `HUDController.luau:318, 358, 585, 635`, `DynamicHUDController.luau:122, 180, 244`, `OddsScreen.luau:121, 244`, `PetsScreen.luau:66`, `DailyScreen.luau:63`. Look at each once in the sweep sheet.
`ShopScreen.luau` cards already use bright gradients (`cardColors`, line 156). No change.

### A.6 Text on bright cards

Rule: on a tone card, text is white (or a bright accent) with a black outline of 0.1 or more. `Kit.text` already defaults to 0.1 (`ScreenKit.luau:301`). No grey text. Smaller size marks less important text, not lower contrast. This is what the reference does ("Common" under "Blaster").

Check: add a `lowContrast` list to `tools/gates/ui_probe.luau`. For each shown text label:
- background = the nearest ancestor with `BackgroundTransparency < 0.6`. Use its colour. If it has a `UIGradient`, use the mean of the first and last key.
- compute the WCAG contrast ratio of text against background.
- flag the label when the ratio is under 3 and it has no `UIStroke` of thickness 0.07 or more whose colour differs from the text colour by a ratio of 4.5 or more.

### A.7 Checks for A

| Check | Tool | Pass rule |
|---|---|---|
| layout | `python tools/ship.py --sweep --hud` (PC and a 20:9 phone: `screens_sweep.py`, `hud_shots.py`, `ui_probe.luau`), then in Play `python tools/ui_sweep.py` and `python tools/screens_sweep.py pc_16x9 mac_16x10 ipad_4x3 phone_16x9 phone_19x9 phone_20x9 ultrawide_21x9` for all 7 shapes | validate 0, offscreen 0, smallTargets 0, smallText 0, clipped 0, overlaps 0, and the new lowContrast 0 |
| tiles equal | new lines in `ui_probe.luau`: read the six sidebar buttons' `AbsoluteSize` | all six equal within 1 px, on `pc_16x9` and `phone_20x9` |
| no leak | `python tools/ship.py --leak` | counts flat, as today |
| no dark leftovers | search `src/client` for the four old literals: `fromRGB(7, 11, 28)`, `fromRGB(4, 8, 20)`, `fromRGB(8, 14, 34)`, `fromRGB(22, 70, 34)` | no hits |

Owner judges by eye: the sweep sheets in `qa/screens/` next to `grid.jpg`. The header colour per screen. The side tiles on PC and phone.

Risk: a screen placed something in the old floating-title strip. Fallback: the body rectangle is unchanged on PC (`hh = HEADER_H`), so only small phones move, by 4 % of the panel height.

---

## B. Stamina bar beside the character

All edits are in `src/client/DynamicHUDController.luau`.

Decided by planner (P2): a projected element inside the existing `FlightHUD` ScreenGui. Reason: a BillboardGui cannot be clamped away from the altitude bar or the safe area, changes size with camera distance, and is invisible to the HUD area audit (`measureArea`, line 375).

Decided by planner (P3): the bar stays on the right of the character. Reason: the numbers below show it never comes near the altitude bar, and a bar that jumps sides while the player steers is hard to find.

### B.1 Where it sits

World anchor each frame:

```lua
local SPAN = { 12.08, 12.56, 13.18, 13.40, 13.90, 15.16 } -- assets/models/VoxelWings/*.json "span", tiers 1..6
local tier = math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, 6)
local R = 0.45 * SPAN[tier] + 1.0 -- 6.4, 6.7, 6.9, 7.0, 7.3, 7.8 studs: just past the swept wing tip
local world = hrp.Position + cam.CFrame.RightVector * R + cam.CFrame.UpVector * 0.6
local p = cam:WorldToScreenPoint(world) -- docs: this one accounts for the gui inset, so it matches AbsolutePosition
local x = (p.X - gui.AbsolutePosition.X) / gui.AbsoluteSize.X
local y = (p.Y - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y
```

Decided by planner: `R` comes from a table, not from the model. Reason: the wing model's extents change every frame while it flaps.

Then clamp, then smooth, then place:

```lua
local half = 0.5 * 0.046 * fk * mt.H / mt.W
local xMax = 1 - UITheme.ux(mt, 0.006 + 0.06 * fk + 0.02) - half -- left of the altitude cluster (layoutAltitude, line 196)
x = math.clamp(x, UITheme.ux(mt, 0.03) + half, xMax)
y = math.clamp(y, 0.16, if mt.Touch then 0.70 else 0.84)
if mt.Touch and x > 0.78 then y = math.min(y, 0.58) end -- the jump button corner
sx += (x - sx) * (1 - math.exp(-18 * dt)) -- first frame after show: sx, sy = x, y
sy += (y - sy) * (1 - math.exp(-18 * dt))
el.Stamina.Position = UDim2.fromScale(sx, sy)
```

Run this in `RunService:BindToRenderStep("ConstellationStaminaBar", Enum.RenderPriority.Camera.Value + 2, ...)`. The camera is bound at Camera + 1, so the bar reads this frame's camera. Bind when the flight HUD shows and unbind when it hides (`onFlightState`, line 459). Hub cost is then zero. Hide the bar when `p.Z <= 0`.

Measured place of the bar (flight camera from `src/client/CameraController.luau:140-152`: back `16 + 10k`, up `5 + 2.5k`, look 30 ahead, FOV 80 to 92):

| Tier | R studs | Character y on screen | Bar is right of the character by (share of width) 16:9 / 4:3 / 20:9 | Furthest right the bar centre gets, 16:9 / 4:3 |
|---|---|---|---|---|
| 1 | 6.4 | 0.60 | 0.107 / 0.142 / 0.085 | 0.68 / 0.75 |
| 2 | 6.7 | 0.60 | 0.098 / 0.131 / 0.079 | 0.68 / 0.74 |
| 3 | 6.9 | 0.59 | 0.092 / 0.122 / 0.073 | 0.69 / 0.75 |
| 4 | 7.0 | 0.58 | 0.084 / 0.112 / 0.067 | 0.68 / 0.75 |
| 5 | 7.3 | 0.58 | 0.078 / 0.104 / 0.063 | 0.68 / 0.74 |
| 6 | 7.8 | 0.57 | 0.078 / 0.105 / 0.063 | 0.68 / 0.73 |

"Furthest right" is at full steady sideways speed, where the camera lags by `steerX / 6` studs. The altitude cluster starts at x 0.95 or more on every shape. They do not meet. The clamp is only a guard for the launch blend and the dive.

### B.2 Size and build

- New `buildStamina(parent)` replaces `buildBars` (line 254). Cluster `"StaminaBar"`, a CanvasGroup from `UITheme.cluster`, centre anchored, z 4. Add it to `flightGroups`.
- Track: `UITheme.progressBar(g, { Name = "Track", Vertical = true, Kind = "Lime", Corner = 0.5, Stroke = 0.16 })`. The `Vertical` option already exists (`UITheme.luau:901`).
- Icon: `UITheme.icon(g, "icon_wings", ...)` under the track.
- Layout units (times `fk`, the flight scale, line 78): cluster 0.046 wide by 0.205 high. Track `math.max(0.020 * fk, 9 / mt.H)` wide by `0.165 * fk` high, centre at y `0.085 * fk`. Icon `0.030 * fk`, centre at y `0.187 * fk`.
- In pixels: 1080p PC 22 x 178. A 360 px high phone 9 x 71.
- Screen area: 0.5 % on 16:9. The old bottom bars took 3.3 %.
- `ST_FILL` (line 543) becomes `UDim2.fromScale(1, i / N_FILL)`.

### B.3 Behaviour

| State | Look |
|---|---|
| over 50 % | Lime fill |
| 20 to 50 % | Gold fill |
| under 20 % | Red fill. The existing shake, once every 0.9 s (`SHAKE_EVERY`, `UITheme.shake(el.Stamina)`). |
| under 10 % | also: the track outline goes red and back, one slow pulse per 0.7 s (a tween, no strobe) |
| star ring picked up | `UITheme.pop(el.Stamina, 0.25, 0.3)` on `Signals.PickupCollected` when `effect.Kind == "Ring"` |
| stamina 0 (stall) | fades with the other flight gauges, as today (`FLIGHT = { Flying = true }`, line 39) |
| Reduced Motion | colour only. No shake, no pulse, no pop. Position smoothing stays (it removes jitter). |

`updateStamina` (line 286) keeps its 0.5 % steps and its on-change writes.

### B.4 What happens to the old bars

- Delete `BW, SH, BGAP, OH`, `BH` (43-44), `makeBar` (243), `buildBars` (254), `layoutBars` (278) and their `el` fields.
- Overdrive: Decided by planner: no charge bar in flight. Reason: the charge cannot change in flight. Show a small pill `"OdChip"` under the arrival pill (top centre, y 0.115) only while `OverdriveRemaining > 0`. Text as today: `"x4 POWER 1:32"`. Kind `Gold`. `updateOverdrive` (315) shrinks to that. The hub's Overdrive button is unchanged.
- `measureArea` (384): replace `absArea(el.StHolder) + absArea(el.OdHolder)` with `absArea(el.Stamina) + absArea(el.OdChip)`.
- `layout` (493): call `layoutStamina(mt)` in place of `layoutBars(mt)`.

### B.5 Phones

- The gui uses `ScreenInsets = CoreUISafeInsets` (`UITheme.luau:555`). `AbsolutePosition` and `AbsoluteSize` already leave out notches. The clamp keeps the bar inside.
- The bar never takes input.

### B.6 Checks for B

New probe `tools/stamina_probe.py`, built on the `hud_shots.py` pattern. It starts one AutoTest flight at tier 1 and one at tier 6 on `pc_16x9`, `ipad_4x3` and `phone_20x9`. Three times per flight it reads the bar's rectangle, the character's screen point and the Altitude rectangle.

| Pass rule |
|---|
| bar centre x minus character x is between 0.05 and 0.16 of the screen width |
| the bar rectangle is inside the gui rectangle |
| the bar and Altitude rectangles do not overlap |
| `HudFlightAreaPct` is 12 or less |
| no `Bars` instance is left under `FlightHUD` |

Owner judges by eye: one flight on PC and one on a phone shape. Is the bar easy to read at a glance, and does it cover the wings?

Risk: camera shake makes the bar buzz. Fallback: lower the smoothing rate from 18 to 10.

---

## C. Wing flapping and wing sounds

Main file: `src/client/Flight/WingMotion.luau`.

### C.1 Why today's beat does not read

The fly target is plus or minus 8 to 14 degrees at 0.55 to 1.25 beats a second (lines 191-197). It then passes through soft springs (`SPRING`, Inner `w = 16, z = 0.55`, Outer `w = 11, z = 0.42`). At 2 beats a second the Outer spring lags by 108 degrees, and any sharp downstroke is smoothed away.

Decided by planner (P4): posture (bank, climb, mode changes) keeps going through the springs. The beat is a curve added after the springs. Reason: exact control of the downstroke, and mode changes stay smooth.

Which axis is the flap: the Seg joint frame is the wing Root's frame (`src/server/Systems/HubServer.luau:509-512`). The existing `f` turns about Z, the body's back-to-front axis. From the chase camera that is tips up and down on screen. Keep it as the main beat.

### C.2 Per tier style

Tier comes from the player attribute `EquippedWingTier` (replicated, `docs/CONTRACTS.md:107`). It works for other players too.

```lua
local STYLE = {
	[1] = { kind = "feather", hz = 1.90, up = 34, down = 26, bob = 0.28, sfx = "WingFlap",    pitch = 1.25 }, -- FeatherStarter
	[2] = { kind = "feather", hz = 1.80, up = 36, down = 27, bob = 0.30, sfx = "WingFlap",    pitch = 1.12 }, -- PrismFeathers
	[3] = { kind = "feather", hz = 1.70, up = 36, down = 28, bob = 0.30, sfx = "WingFlap",    pitch = 1.00 }, -- ThunderWings
	[4] = { kind = "jet",     hz = 1.10, up = 8,  down = 6,  bob = 0.12, sfx = "WingJet",     pitch = 1.00 }, -- AeroJets
	[5] = { kind = "crystal", hz = 0.75, up = 16, down = 10, bob = 0.16, sfx = "WingCrystal", pitch = 1.00 }, -- LunarShards
	[6] = { kind = "feather", hz = 1.25, up = 40, down = 30, bob = 0.40, sfx = "WingFlapBig", pitch = 0.86 }, -- GalaxyWings
}
```

`up` and `down` are the Inner segment's top and bottom angles. `bob` is the body's rise and fall in studs.

### C.3 Effort, rate and glide

```lua
local k = math.clamp(speed / 250, 0, 1)                       -- speed and climb already exist (lines 259-270)
local e = math.clamp(0.45 + 0.35 * k + 0.5 * math.max(0, climb) - 0.35 * math.max(0, -climb), 0.2, 1.2)
if mode == "launch" or since < 1.2 then e = 1.2 end            -- hard beats out of the launch
local hz = style.hz * (0.8 + 0.4 * e)                          -- feather T1: 1.7 to 2.4 beats a second
local a = 0.7 + 0.3 * e                                        -- amplitude scale
rig.phase = (rig.phase + hz * dt) % 1                          -- per rig, so a rate change never jumps the wing
```

Replace the shared clock `t0 = now + plr.UserId % 7` (line 295) with `rig.phase` for the fly beat. Start each rig's phase at `(plr.UserId % 7) / 7`.

Glide (feather only):
- Never glide while `climb > 0.2`, while `k < 0.25`, or in the first 1.2 s.
- Otherwise, after 4 full beats, glide for `0.7 + 0.9 * k` seconds.
- `rig.w` is the beat weight. It eases to 0 in 0.18 s at the start of a glide and to 1 in 0.15 s at the end.
- When the beat comes back, set `rig.phase = 0.62`. The first thing seen is the lift, then the power stroke.
- Jet and crystal styles never glide.

### C.4 The feather beat

```lua
local D = 0.38 -- the downstroke takes 38 % of the cycle, the upstroke 62 %
local function beat(ph: number): number -- +1 at the top, -1 at the bottom
	if ph < D then return math.cos(math.pi * ph / D) end
	return -math.cos(math.pi * (ph - D) / (1 - D))
end
local function upBump(ph: number): number -- 0 in the downstroke, one hump over the upstroke
	return if ph < D then 0 else math.sin(math.pi * (ph - D) / (1 - D))
end
```

Per joint, with `ph = (rig.phase - L.lag * hz) % 1` (layer lag: Top 0, Mid 0.07 s, Bottom 0.14 s, as today) and `amp = L.amp`:

| Value | Formula (degrees) | What it shows |
|---|---|---|
| Inner flap | `((up - down) / 2 + (up + down) / 2 * beat(ph)) * a * w * amp` | fast downstroke, slower upstroke |
| Outer flap, relative to Inner | `(0.55 * (up + down) / 2 * beat(phO) - 22 * upBump(phO)) * a * w * amp`, `phO = (ph - 0.12) % 1` | tip lag, and the tip folds down on the way up |
| Inner sweep | `10 * upBump(ph) * w` | the wing pulls back a little on the upstroke |
| Outer sweep | `16 * upBump((ph - 0.08) % 1) * w` | the wrist folds |
| Twist (Inner) | `-8 * sin(pi * ph / D)` in the downstroke, `+12 * upBump(ph)` in the upstroke, times `a * w` | leading edge down while pushing air |
| Twist (Outer) | 1.5 times the Inner twist | - |

Posture through the springs (the glide pose, and the base under the beat):
`f = 8 - side * bank * 12 + climb * 6`, `s = 22 + max(0, -climb) * 15 - max(0, climb) * 8`, Outer `f = 4`, Outer `s = 6`.

Joint write (line 313 today):

```lua
j.m.Transform = CFrame.Angles(0, -j.side * math.rad(j.s + sBeat), 0)
	* CFrame.Angles(0, 0, j.side * math.rad(j.f + fBeat))
	* CFrame.Angles(math.rad(twist), 0, 0) -- no side factor: a turn about X mirrors onto itself
```

Not verified: which sign of the twist puts the leading edge down. Look at `wing_check.py --fly`. If the leading edge rises on the downstroke, negate `twist`.

Springs in fly mode stay as they are. They now carry only slow posture.

### C.5 Jet wings (tier 4) and crystal wings (tier 5)

Jet (AeroJets). Mechanical wings do not flap. They trim and pulse.

| Part | Motion |
|---|---|
| Posture | Inner `f = 8 - side * bank * 14`. Outer `f = -10 * side * bank` (aileron: the two tips tilt opposite ways in a turn). `s = 14 + 18 * max(0, -climb) - 10 * max(0, climb)`. |
| Thrust pulse | For `ph < 0.12`: sweep `+12 * (1 - ph / 0.12)` and flap `-5 * (1 - ph / 0.12)`. The wings kick back and return. |
| Thrusters | The `Thrust` emitters (line 318 on) go from rate 60 to 160 while `ph < 0.15`. `:Emit(6)` when the phase wraps. |
| Buzz | flap `+ 0.6 * sin(2 * pi * 12 * t)` |
| Sound | `WingJet` when the phase wraps |

Crystal (LunarShards). Floating shards breathe. They do not beat.

```lua
local function lev(ph) -- quick lift (35 %), slow settle
	return if ph < 0.35 then smooth(ph / 0.35) else 1 - smooth((ph - 0.35) / 0.65)
end
```

| Part | Motion |
|---|---|
| Inner flap | `-down + (up + down) * lev(ph)` |
| Outer flap | 0.6 of that, 0.2 of a cycle later |
| Layers | Top, Mid, Bottom lag 0, 0.12, 0.24 of a cycle: a ripple runs down the shards |
| Sweep | `20 - 6 * lev(ph)`: the shards fan out as they lift |
| Shimmer | `+ 2 * sin(2 * pi * 3 * t + jointIndex)` |
| MoonRing | spin speed times `(1 + 1.5 * k)` (`rig.spins`, line 315) |
| Sound | `WingCrystal` at each lift |

### C.6 Body bob and the shared beat

WingMotion publishes the local player's beat each frame:

```lua
State.Beat = { f = beat((rig.phase - 0.04) % 1), w = rig.w, amp = style.bob * a } -- nil when not flying
function M.BeatOf(plr: Player): (number, number, number) -- f, w, amp for any player in range (section G uses it)
```

The body is low when the wings are up and high when they are down: `bobY = -amp * f * w` studs along `CorridorMath.UP`, and a nose pitch of `1.5 * -f * w` degrees.
It is written on the Root joint, not on the HumanoidRootPart (section G.2). Position, hits, telemetry and the camera do not see it.

### C.7 Other modes

| Mode | Change |
|---|---|
| charge, flare, ride, hover | unchanged |
| launch | unchanged for the first 0.25 s (lift, slam to -45, whip). Then the fly beat at effort 1.2. |
| freefall, first 0.35 to 1.3 s of a fall | "trying to flap": Inner `30 * beat(ph)` at 3 beats a second, amplitude falling from 1 to 0.3. Outer held at `+35`. Sweep from 20 to 45. |
| freefall, after 1.3 s | wings blown up round the body: Inner `f = 28 + 6 * wave(t, 0.2)`, `s = -22 + 6 * side`. Outer `f = 20 + 18 * wave(t + 0.05, 0.17)`, `s = -10`. |
| new "lie" | flat and limp on the ground: `f = 0, s = 8`, Outer `f = -4` |
| new "shake" | on standing up: two beats of plus or minus 18 at 5 a second, fading over 0.45 s, then idle |
| walk (hub) | `f = 5 * wave(t, 0.46)` (in step with a run), sweep as today |
| idle (hub) | as today, plus a ruffle every 6 to 10 s: plus or minus 14 at 5 a second for 0.4 s |
| hop | unchanged |
| still (Reduced Motion) | unchanged: every joint at 0. No beat, no bob, no wing sound. |

"lie" and "shake" are chosen by `State.WakePose` (`"lie"`, `"shake"` or nil), set by the cutscene the same way as `State.FallCaught` (`localMode`, line 217).

Other players: `otherMode` (line 236) still picks fly, hop, walk or idle from their speed. Their tier, phase and glide run the same code. `bank` for others stays `-hrp.CFrame.RightVector.Y * 2.5`. For the local player read `State.Tilt.Roll / math.rad(18)` (section D), because yaw now leaks into `RightVector.Y`.

### C.8 Wing sounds

New keys in `src/shared/AudioConfig.luau` (group SFX):

| Key | What | MaxSeconds | Volume | Used by |
|---|---|---|---|---|
| `WingFlap` | short soft feather whoosh | 0.6 | 0.32 | tiers 1, 2, 3. Pitch 1.25, 1.12, 1.00. |
| `WingFlapBig` | heavy wing whoosh | 0.9 | 0.38 | tier 6. Pitch 0.86. |
| `WingJet` | short thruster puff | 0.6 | 0.28 | tier 4 |
| `WingCrystal` | soft glass chime | 0.9 | 0.22 | tier 5 |

All four get `Jitter = J` (the existing small pitch jitter).

When: on the frame a rig's phase wraps, in mode fly or launch, with `rig.w > 0.5`. That is the start of a downstroke. No sound in a glide.

```lua
local pitch = style.pitch * (0.94 + 0.12 * e)
local vol = base * (0.75 + 0.35 * math.min(e, 1)) -- climbing and launching are louder
-- crystal: pitch = style.pitch * SCALE[n % 5 + 1], SCALE = { 1.0, 1.122, 1.26, 1.498, 1.682 } so it sounds like a tune
State.PlaySfx(style.sfx, { Pitch = pitch, Volume = vol })
```

How often: once per beat. 1.3 to 2.4 a second for feathers, about 1 a second for jets, under 1 for crystals. `MAX_VOICES = 3` per key already caps overlap (`src/client/AudioController.luau`).

Other players: `AudioController` plays everything in 2D under SoundService. Add one function:

```lua
-- a pooled 3D voice on a part: for other players' wings
function AudioController.PlayAt(key: string, part: BasePart, opts: { Pitch: number?, Volume: number?, Min: number?, Max: number? }?)
```

It makes (or reuses) a `Sound` named `"Sfx_" .. key` under `part`, with the key's id and SoundGroup, `RollOffMode = Enum.RollOffMode.InverseTapered`, `RollOffMinDistance = 12`, `RollOffMaxDistance = 90`, then plays it. WingMotion calls it for players within 90 studs, at 0.8 of the local volume. At most 3 at once. Skip a call when that Sound is still under 60 % through.

Mix (linear, group times key):
- flap peak 0.8 x 0.32 = 0.26
- wind loop 0.5 x 0.4 x (0.3 to 1.0) = 0.06 to 0.20 (`AudioController`, WindLoop volume by speed)
- music 0.45 x 0.5 = 0.23
- pickups and rings 0.8 x 0.7 to 0.8 = 0.56 to 0.64
The flap sits just over the wind and well under the pickups.

Search terms. Add to `WANT` in `tools/audio_search.py` (it keeps only Roblox, ProSoundEffects, APMOfficial and DistrokidOfficial). The cutscene sounds of section I are listed here too so one search run finds them all.

```python
"WingFlap": (0.8, ["wing flap", "bird wing flap", "feather whoosh", "cloth whoosh short", "flag flap"]),
"WingFlapBig": (1.2, ["large wing flap", "dragon wing flap", "heavy whoosh", "cape whoosh"]),
"WingJet": (0.8, ["thruster burst", "air burst short", "jet puff", "steam burst short"]),
"WingCrystal": (1.2, ["crystal chime", "glass shimmer", "magic twinkle short", "glass ting"]),
"FallWind": (20, ["wind rushing loop", "falling wind", "air rush loop", "skydiving wind"]),
"Heartbeat": (1.6, ["heartbeat single", "heart beat", "heartbeat slow"]),
"BreathIn": (2.0, ["gasp", "breath in", "inhale", "wake up gasp"]),
"BodyThud": (1.0, ["body fall soft", "soft thud", "cloth impact", "pillow thud"]),
"WakeChime": (2.5, ["soft shimmer", "dream chime", "rising sparkle", "magic wake"]),
"PetGreet": (1.2, ["cute chirp", "small animal squeak", "puppy yip", "creature chirp"]),
"FootSoft": (0.5, ["footstep grass soft", "paw step", "soft footstep"]),
```

Log every pick in `assets/audio/PICKS.md` in the table's own format.

If a key finds nothing from an allowed creator, reuse an id that is already in the game:

| Key | Fallback (already in `AudioConfig`) |
|---|---|
| `WingFlap`, `WingFlapBig` | `RingBody` id 9118687058 (0.3 s muted thud) at Pitch 1.6 / 1.1, Volume 0.25 |
| `WingJet` | `RingBody` id at Pitch 0.7 |
| `WingCrystal` | `PickupChime` id 9126073001 at Volume 0.16 |
| `FallWind` | `WindLoop` id 9119413023 at Pitch 1.3 |
| `Heartbeat` | `LaunchThump` id 9113551901 at Pitch 0.55, Volume 0.35, played twice 0.18 s apart |
| `BodyThud` | `PickupBody` id 9118686853 at Pitch 0.6 |
| `WakeChime` | `LandingChime` id 9116418035 at Volume 0.4 |
| `PetGreet` | `RevealPop` id 9120442381 at Pitch 1.6, Volume 0.35 |
| `BreathIn`, `FootSoft` | leave the id empty. The gate allows empty ids and the beat plays without it. |

### C.9 Checks for C

| Check | Tool | Pass rule |
|---|---|---|
| beat size and shape | new `tools/wingbeat_probe.py`: equip each tier with the `TestWing` seam, fly AutoTest, sample the Top Inner joint's flap angle for 4 s at 60 Hz | feather tiers: peak to peak 45 degrees or more; the falling part of each cycle takes 0.30 to 0.45 of it; 1.2 to 2.6 cycles a second. Tier 4: under 20 degrees peak to peak, and a sweep kick of 8 degrees or more. Tier 5: 20 to 32 degrees at under 1.1 cycles a second. |
| Reduced Motion | same probe with the setting on | every joint within 0.5 degrees of 0 |
| looks | `python tools/wing_check.py --fly 1 2 3 4 5 6` and `python tools/wings_probe.py` | pictures saved, no script errors |
| sound lengths | `python tools/check_sound_lengths.py` | `long=0 failed=0` |
| loudness | record one flight with `tools/reveal_clip.py` (or `review_play.py`), then `ffmpeg -i clip.mp4 -af volumedetect -f null -` | `max_volume` at or under -1.0 dB |
| cost | `python tools/hub_cost.py 30` in the hub, and PerfStats "WingMotion" in a flight | client mean under 2.0 ms a frame; WingMotion's own share under 0.15 ms |

Owner judges by eye and ear: does each tier read as its own kind of wing, is the flap sound pleasant after ten flights, is the tier 5 chime too busy.

Risk: the beat sound tires the ear. Fallback: play it on every second beat at cruise (`e < 0.8`), every beat only when climbing or launching.

---

## D. Three-axis tilt in flight

File: `src/client/FlightClient.luau`, the block at lines 1020-1027 in `stepFlight`.

### D.1 Today

Roll only: `rollTarget = clamp(-vx / steerX, -1, 1) * MAX_BANK` (18 degrees), smoothed at rate 8. Pitch is fixed at `PITCH` (55 degrees). No yaw.

### D.2 New

```lua
-- constants
local ROLL_MAX, YAW_MAX, PITCH_MAX = math.rad(16), math.rad(8), math.rad(7)
local ROLL_CAP, YAW_CAP, PITCH_CAP = math.rad(20), math.rad(10), math.rad(9)
local SPR = { roll = { w = 9, z = 0.55 }, yaw = { w = 7, z = 0.6 }, pitch = { w = 8, z = 0.65 } }

-- per frame, in stepFlight, where bank was computed
local ux = 0.55 * math.clamp(vx / steerX, -1, 1) + 0.45 * ix   -- ix, iy: this frame's steer input, -1..1
local uy = 0.55 * math.clamp(vy / steerY, -1, 1) + 0.45 * iy   -- the input leads, the speed follows
local rT, yT, pT = -ux * ROLL_MAX, -ux * YAW_MAX, uy * PITCH_MAX
if reduced() then rT, yT, pT = 0, 0, 0 end
local h = math.min(dt, 1 / 60)                                  -- substep: stable at low frame rates
for _ = 1, math.max(1, math.ceil(dt / h)) do
	roll, rollV = spring(roll, rollV, rT, SPR.roll.w, SPR.roll.z, h)
	yaw, yawV = spring(yaw, yawV, yT, SPR.yaw.w, SPR.yaw.z, h)
	pitchD, pitchV = spring(pitchD, pitchV, pT, SPR.pitch.w, SPR.pitch.z, h)
end
local wob = if reduced() then 0 else 1                           -- slow "floating on air" wander
local r = math.clamp(roll + wob * math.rad(1.0) * math.sin(now * 1.95), -ROLL_CAP, ROLL_CAP)
local y = math.clamp(yaw + wob * math.rad(0.6) * math.sin(now * 1.45 + 1.3), -YAW_CAP, YAW_CAP)
local p = math.clamp(pitchD, -PITCH_CAP, PITCH_CAP)
local cf = CFrame.lookAt(pos, pos + CorridorMath.DIR, CorridorMath.UP)
	* CFrame.Angles(0, y, 0) * CFrame.Angles(0, 0, r) * CFrame.Angles(-(PITCH - p), 0, 0)
State.Tilt = { Roll = r, Yaw = y, Pitch = p }
```

`spring` is the same step as `WingMotion.springStep` (line 243): `v += (w * w * (goal - x) - 2 * z * w * v) * dt; x += v * dt`.
`ix, iy` already exist: `local ix, iy = steerInput(steerX)` (line 997). `steerY` is new: `local steerY = steerX * 0.7`, the vertical cap the code already uses on line 1000.

Signs: flying right (`ux > 0`) rolls the right side down, turns the nose right (yaw is negative: a positive turn about Y goes left) and so on. Climbing (`uy > 0`) lifts the nose, so the forward lean gets smaller.

Springiness:

| Axis | Target at full input | Spring | Overshoot | Time to rise | Hard cap |
|---|---|---|---|---|---|
| roll | 16 | w 9, z 0.55 | 12.6 % | about 0.20 s | 20 |
| yaw | 8 | w 7, z 0.60 | 9.5 % | about 0.26 s | 10 |
| pitch | 7 | w 8, z 0.65 | 6.8 % | about 0.22 s | 9 |

The existing launch blend (`startCF:Lerp(cf, easeOut(flightClock / LAUNCH_BLEND))`) stays. Reset all three springs to 0 at launch.
Replace every later read of `bank` with `r`: the pose code (`b = bank / MAX_BANK`, line 392) becomes `b = r / math.rad(18)`.

### D.3 What does not change

- Position: `pos` is computed as before. Only the rotation of `root.CFrame` changes. `root.AssemblyLinearVelocity` is unchanged.
- Hits: `checkHits` uses the computed `pos`.
- Telemetry: `State.Run.S`, `Ox`, `Oy` and the 10 Hz send are unchanged. The server samples `root.Position` (`src/server/Systems/FlightServer.luau:268-282`).
- Camera: `flightCFrame` reads `hrp.Position` and the corridor axes only (`CameraController.luau:140-152`). The body tilt never turns the camera. The camera's own roll stays capped at 3 degrees.
- Reduced Motion: all three targets are 0 and the wander is off. The springs settle flat.

### D.4 Checks for D

New probe `tools/tilt_probe.py`. It needs one Studio-only seam in `FlightClient.steerInput`: when `RunService:IsStudio()`, the player attributes `QASteerX` and `QASteerY` (numbers, -1..1) replace the steer input. The probe flies AutoTest with `QASteerX` stepping -1, 0, 1 every 1.5 s, then with `QASteerY`, and samples at 20 Hz.

| Pass rule |
|---|
| roll within 20.5, yaw within 10.5, pitch change within 9.5 degrees at every sample |
| after a step, roll passes 90 % of its target within 0.35 s and overshoots by 5 to 20 % |
| `CorridorMath.toCorridor(hrp.Position)` and `State.Run.S / Ox / Oy` agree within 0.05 studs at every sample |
| with Reduced Motion on, all three stay within 0.5 degrees |
| `python tools/ship.py --flight` and `--soak` still pass: same pickups collected, no `PositionJump` or `OffPath` shadow flags |

Owner judges by eye: slight and springy, not seasick. Try a hard left-right-left.

Risk: yaw makes pickups look off-centre to the player. Fallback: `YAW_MAX` 8 to 5.

---

## E. Pens instead of pedestals

Owner: pedestals go. The best 4 to 10 pets walk freely inside the fenced plot. Same limit and income. "Extra pedestal" becomes "extra pen space".

Decided by planner (P5): the `Pedestal_<k>` parts stay, invisible, as data carriers. Each sits under a small nest at the side of the pen. Reason: the server, the save, the remotes, `PedestalPlan`, `WorldBillboards` and nine tools all key on these parts and their attributes. A nest also gives each pet a home to sit on, and nests show how many spaces the pen has.

### E.1 Plot layout (`src/shared/Config/WorldConfig.luau:55-70`)

Plot-local frame: X across, -Z the open front, +Z the back fence (`PlotCFrame`, line 47). The plot is 44 x 44. The fence stands at 21. The banner stands at (0, 18) (`BannerPosition`, line 78).

Keep the table's name and fields. New values:

| Slot | U | V | Bay | K |
|---|---|---|---|---|
| 1 | -15.5 | 14.5 | 12 | 1 |
| 2 | 15.5 | 14.5 | 12 | 1 |
| 3 | -15.5 | 7.25 | 12 | 1 |
| 4 | 15.5 | 7.25 | 12 | 1 |
| 5 | -15.5 | 0 | 12 | 1 |
| 6 | 15.5 | 0 | 12 | 1 |
| 7 | -15.5 | -7.25 | 12 | 1 |
| 8 | 15.5 | -7.25 | 12 | 1 |
| 9 | -15.5 | -14.5 | 12 | 1 |
| 10 | 15.5 | -14.5 | 12 | 1 |

Nests line both side fences, back to front in unlock order. The middle 23 x 30 studs is free for walking. The first four (a new player's `MaxPedestals = 4`) are at the back, in view through the gate.

Add beside it:

```lua
WorldConfig.Pen = { HalfX = 11.5, FrontZ = -17.5, BackZ = 12, Gate = 14, Nest = 3.6, Fit = 13 }
```

`HalfX`, `FrontZ`, `BackZ`: the walk zone. `BackZ = 12` keeps pets 5 studs in front of the banner. `Gate`: width of the gap in the front fence. `Fit`: the longest side a pen pet is drawn at.

All bays are equal, so `PedestalPlan.Plan` breaks the tie by slot number (`src/shared/PedestalPlan.luau:57-62`). The widest pet still lands in slot 1. gate0's "widest in the centre" check (`plan[1] == widestUid`, `tools/gates/gate0.luau:191`) still passes.

### E.2 World builder (`src/server/WorldBuilder/Plots.luau`)

| Lines | Change |
|---|---|
| 25 | `PED_SIZE = Vector3.new(4, 2.6, 4)` becomes `Vector3.new(3.6, 0.5, 3.6)` |
| 56-58 | the carrier part: `bottom = topY - 0.05`, `Transparency = 1`, `Solid = false`, `Shadow = false`. It is never seen and never collides. |
| 61-74 | the visual: `Util.Asset(ctx, "Props", "PenNest")`, no `ScaleTo`, still named `"PedestalVisual_" .. k`, pivot at `(p.X, topY - 0.05, p.Z)`. Tint its `Kind == "tint"` parts with `accent`, as the fence does. If the asset is missing: one `Cyl` disc 3.6 wide and 0.3 high in straw `RGB(236, 204, 128)`, so the world builds before the art lands. |
| 76 | delete the `GlowRing_<k>` line |
| 77-80 | `PetSocket` at `(0, 0.25, 0)`: the nest top |
| 81-91 | every attribute stays. `Bay` is now 12 from the table. |
| 93 | the Sign's lift 6.5 becomes 2.2 (low over an empty nest; the client lifts it over a pet) |
| 117-119 | after the three walls add two front walls: `wall(-14, -edge, 13.1, 1, 0.04)` and `wall(14, -edge, 13.1, 1, 0.04)`. They cover x 7.45 to 20.55 on each side and leave the 14 stud gate open. The 0.04 lift keeps them off the side walls' planes. |
| 169 | the summary text: "pedestals" becomes "pen spaces" |

World parts: 80 glow rings go, 16 walls come. About 2,108 of 2,500.

### E.3 Art (`tools/art/hub_decor.py`)

`PlotFence` (lines 128-157). Blender front is -Y.
- Cap 1800 becomes 2200. The envelope stays (44, 3.6, 44).
- Add the posts `(-7.0, -21.0)` and `(7.0, -21.0)` to `posts`.
- Front base strips: `m.blk((13.1, 0.9, 0.45), at=(sx * 14.0, -21.0, 0.125), pal="White")` for `sx` in (-1, 1).
- Front rails: `t.blk((14.0, 0.35, 0.45), at=(sx * 14.0, -21.0, z), pal="Tint")` for `z` in (1.2, 2.3).
- One diamond per front run at `(sx * 14.0, -21.0, 1.75)` and two pickets at `sx * 14.0 +- 3.5`, copied from the back run's lines.
- The script's own coplanar check will say if a strip shares a plane with a side strip. Shorten the front strip by 0.1 if so.

New prop `PenNest`:

```python
@prop(200, (3.6, 0.6, 3.6))
def PenNest():
    """low octagon nest: a straw rim, a pale inner step and a cushion; Tint = the cushion (the plot colour in game)"""
    p = Prop("PenNest")
    m, t = p.main(), p.tint()
    octo(m, 3.6, 0.0, 0.34, "Straw", uvflat=False)
    octo(m, 3.3, 0.32, 0.5, "Stone", bottom=False)
    octo(t, 2.7, 0.3, 0.44, "Tint", bottom=False)
    return p
```

Add `"Straw": (236, 204, 128)` to `PAL` (line 37).

Commands (main chat):

```
"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/hub_decor.py -- PlotFence PenNest views
python tools/hub_props_swap.py PlotFence PenNest
python tools/build_world.py Plots
```

### E.4 Who walks where: a schedule every client can compute

Decided by planner (P6): each pet's path is a pure function of the server clock and a seed. Reason: all clients agree with no remotes, no server cost, and a player who joins late sees the same thing.

Clock: `workspace:GetServerTimeNow()` (checked on create.roblox.com: "the client's best approximation of the current time on the server").

Time is cut into 6 second slots per pet. Even slots are moves. Odd slots are rests at the place just reached. A place depends only on the seed and the slot number, never on history.

```lua
local PEN = WorldConfig.Pen
local PEN_SLOT, PEN_TURN = 6, 0.35

local function rnd(seed: number, n: number, k: number): number -- 0..1, the same on every client
	return Random.new(seed * 7919 + n * 104729 + k * 31):NextNumber()
end

-- where pet d stands at the end of move slot n (n even). Plot-local x, z.
local function penSpot(d: Display, n: number): (number, number)
	if rnd(d.seed, n, 3) < 0.18 then
		return d.homeX, d.homeZ -- a visit to its own nest
	end
	local r = d.reach * math.sqrt(rnd(d.seed, n, 1))
	local th = 2 * math.pi * rnd(d.seed, n, 2)
	local m = math.max(0, d.half - 3) -- big pets keep further from the fence
	return math.clamp(d.terrX + r * math.cos(th), -PEN.HalfX + m, PEN.HalfX - m),
		math.clamp(d.terrZ + r * math.sin(th), PEN.FrontZ + m, PEN.BackZ - m)
end
```

Per pet, set once in `refreshPedestal`:

| Field | Value |
|---|---|
| `seed` | `plotIndex * 1000 + slot * 37 + (sum of the species name's bytes) % 997` |
| `off` | `rnd(seed, 0, 9) * 2 * PEN_SLOT`: pets do not move in step |
| `terrX, terrZ` | its home ground: `6 * cos(a)`, `-2 + 7 * sin(a)` with `a = (slot - 1) / 10 * 2 * pi + plotIndex` |
| `reach` | `math.clamp(walkSpeed * 2.6, 5, 12)`: a slow pet stays near, a fast one roams |
| `half` | half of the pet's longest side at its shown scale |
| `homeX, homeZ` | the nest, moved toward the middle by `math.max(0, half - 1.8)` so a big pet sits inside the fence |
| `walkSpeed` | from its gait and leg length (section F.4) |

Each frame the pet is posed:

```lua
local T = workspace:GetServerTimeNow() + d.off
local n = math.floor(T / PEN_SLOT)
local u = T - n * PEN_SLOT -- seconds into the slot
```

On a slot change (once per 6 s per pet) compute and keep `A = penSpot(n - 2)`, `B = penSpot(n)` for an even `n`, or the rest place `penSpot(n - 1)` and the place before it for an odd `n`.

Move slot (even `n`):
- `dist = |B - A|`. Under 1.5 studs: treat the slot as a rest.
- 0 to 0.35 s: turn in place toward B (section F.4, "turn").
- Travel time `tau = math.clamp(dist / walkSpeed, 1.2, 5.0)`. If `dist / tau > 1.35 * walkSpeed` the pet uses its run gait for this move, otherwise its pen gait.
- Progress `s = ease((u - 0.35) / tau)`. Position `A + (B - A) * s`. Distance walked `dist * s` drives the leg phase.
- After arrival: rest until the slot ends.

```lua
local function ease(x: number): number -- speed ramps up over 15 %, holds, ramps down over the last 15 %
	x = math.clamp(x, 0, 1)
	local a, v = 0.15, 1 / 0.85
	if x < a then return 0.5 * v * x * x / a end
	if x > 1 - a then return 1 - 0.5 * v * (1 - x) * (1 - x) / a end
	return v * (x - a / 2)
end
```

Rest slot (odd `n`). The action comes from `rnd(seed, n, 5)`:

| Roll | Action | What it does |
|---|---|---|
| (the move before ended at the nest) | sit | sits or lies on its nest |
| under 0.40 | look | the body turns by `(rnd(seed, n, 6) - 0.5) * 80` degrees, then the head looks at two points for 1.5 s each. If a player is within 12 studs, it looks at the player instead. |
| 0.40 to 0.70 | sit | sits down at 0.4 s, stands at 5.3 s |
| 0.70 to 0.88 | fuss | the species' own idle at full strength (sniff, peck, groom: the `PetStyles` idle layer) |
| 0.88 to 1 | trick | its signature trick (`Handle:Trick`), only near the camera and inside the `PetStyles` trick cap; otherwise "look" |

Fence and banner: targets are clamped to the walk zone, a convex box, so straight paths stay inside it. Nests are outside the zone (x 13.7 or more). The banner is behind `BackZ`. The gate gap is treated as fence.

Flying pets. `PetsConfig` marks 12 species `Flying = true`. Each gets a pen mode:

| Mode | Species | In the pen |
|---|---|---|
| ground | the 12 non-flying species | walk, hop, waddle, stomp or bounce |
| air | OrbitDrone, AlienJelly, GalaxyShark, StarHamster, RainbowPegasus, ThunderOwl, GoldenRobin, StarlightPhoenix | fly the same schedule at height `(2.2 + 2.3 * rnd(seed, 0, 8)) * sqrt(scale)`. At rest they hover. "sit" at the nest means landing on it: the height eases down over 0.8 s, wings fold, legs reach out. |
| both | LightningGriffin, StormDragon, NebulaDragon, AstroCat | `rnd(seed, math.floor(n / 4), 7) < 0.5` picks ground or air for 4 slots. The change takes the first 0.8 s of a move: crouch, push, climb (or the reverse). |

Avoiding each other. The schedule spreads home grounds, but paths cross. A local, cosmetic push fixes that:
- For every pair of posed pets in the same plot and the same layer (ground with ground, air with air): if their centres are closer than `0.9 * (half1 + half2)`, push each away by half the overlap.
- A player's character within 3 studs counts as an obstacle of radius 2.
- The push offset is capped at 2.5 studs, kept inside the walk zone, and eases back to 0 at rate 2 a second.
- This differs a little per client. The scheduled places are identical, so everyone still sees the same pet at the same spot to within 2.5 studs.

Reduced Motion (P13): no wander. Every pet sits on its nest and breathes. `poseRig` already freezes joints when the setting is on (`PetVisualController.luau:419`).

### E.5 Drawing the pen (`src/client/PetVisualController.luau`)

`refreshPedestal` (lines 1232-1303):
- Size rule (line 1255-1256). Replace the bay rule with the pen rule:
  ```lua
  local fit = PEN.Fit / (PetsConfig.Footprint[species] or 5)
  scale = math.min(scale, math.max(fit, if scale >= 2.5 then 1.6 elseif scale >= 1.75 then 1.3 else 1))
  ```
  A Colossal Nebula Dragon is drawn 13 studs long. A Colossal Sky Chick is drawn at its full 2.5. The sign still shows the true size.
- Start place: the nest. Facing: toward the plot centre.
- `ShownTop` (line 1262): keep.
- `RarityRing` (1263-1276): keep it, but size it to the pet: `ringD = 0.9 * math.max(ext.X, ext.Z)`. It now follows the pet on the ground: add it to `moveParts` each time the pet is posed, at `CFrame.new(x, groundY + 0.07, z) * CFrame.Angles(0, 0, math.pi / 2)`. Flying pets keep the ring on the ground under them.
- Label: `local sign = ped:FindFirstChild("Sign"); sign.Adornee = model.PrimaryPart`. The Root part moves with the pet, so the label follows. `clearDisplay` (1213) sets `sign.Adornee = nil`.
- Nest look, on every `Unlocked` change: `PedestalVisual_<k>` parts get `LocalTransparencyModifier = 0` when unlocked, `0.6` when locked and the plot is mine, `1` when locked and not mine. On a change from locked to unlocked within 60 studs: scale the nest from 0.2 to 1 over 0.35 s (back-out) and play the existing reveal burst (`M.PlayRevealBurst(position, "Common")`).

`stepDisplays` (1363-1384) becomes `stepPens`. Constants:

```lua
local PEN_RANGE = 160  -- was PEDESTAL_RANGE = 120
local PEN_NEAR = 45    -- every pet inside this is posed every frame, with limbs and style
local PEN_NEAR_MAX = 12
local PEN_MID = 90
local PEN_PARTS = if UserInputService.TouchEnabled then 110 else 220 -- part writes a frame for everything else
```

- Near (up to 12 pets inside 45 studs): every frame. Limbs, follow-through, `PetStyles` at lod 0.
- Mid (45 to 90 studs): in turn, with 70 % of `PEN_PARTS`. Limbs yes, `PetStyles` at lod 1.
- Far (90 to 160 studs): in turn, with the other 30 %. The body moves as one piece: no joints, no IK.
- Beyond 160: not posed. `st:Sleep()` as today.
- All motion is by clock and distance, not by frame count, so a slow rate only makes it coarser.
- `PEDESTAL_PER_FRAME` and `PEDESTAL_RANGE` go.

Cost with 8 full plots (80 pets, about 14.75 parts each after limbs):

| | PC | Phone |
|---|---|---|
| near pets (own plot, 10) | 148 writes a frame | 148 |
| everything else | 220 a frame: mid pets at about 30 Hz, far pets at about 5 Hz | 110 a frame: mid about 15 Hz, far about 3 Hz |
| estimated script time | about 0.36 ms | about 0.8 ms |

The estimate uses Day 6's hub figure as an upper bound: 0.125 ms a frame for the whole client while posing about 160 parts (`docs/DAY6_BUILD_LOG.md:89`), with phones taken as 4 times slower. The budget is 2.0 ms. It must be measured (E.9).

Fallback if a phone is over budget: weld each Face and Glow piece to its parent part and pose only the parent. That cuts writes by about 40 %. Not verified: whether `BulkMoveTo` carries welded parts along. Test it on one pet before relying on it.

### E.6 Labels, income and capacity (`src/client/UI/WorldBillboards.luau`)

| Lines | Change |
|---|---|
| 181-184 | `lift`: when `sign.Adornee` is the pet, `lift = top + 1.2`. Otherwise (empty nest) `lift = 1.6`. |
| 196-197 | pet labels show inside 40 studs (was the sign's 65). Ten moving labels at full range crowd the plot. |
| 202 | `"LOCKED"`, `"Buy pen space in the Shop"` (owner only, as today) |
| 204 | `"FREE SPACE"`, `"Your next pet moves in"` (owner only) |
| 206-209 | unchanged: name in the rarity colour, `"+N/s"` in Cash green. `setTags` still adds "GIANT x2.5 - GOLDEN x2". |
| 220 | banner sub line: `"+N/s  -  Pen 6/10"`. Count nests with a pet and nests with `Unlocked` from the attributes. |

Income: the per-pet `"+N/s"` and the banner total. Decided by planner: no new coin pop per pet on each collect tick. Reason: 80 pops every 5 seconds is clutter, and the HUD counter already ticks.

Upgrades in the world: a locked nest is a ghost with a "LOCKED" sign for its owner and hidden for everyone else. Buying a space pops the nest in with a burst. The banner count goes up. The toast says "Extra Pen Space bought!".

### E.7 Text that says pedestal

| File and line | Now | New |
|---|---|---|
| `UI/ShopScreen.luau:43` | "Extra Pedestal", "+1 pedestal on your base plot." | "Extra Pen Space", "+1 pet in your pen." |
| `UI/ShopScreen.luau:48` | "+25% Luck, +1 Pedestal" | "+25% Luck, +1 Pen Space" |
| `UI/ShopScreen.luau:57` | "+1 pedestal" | "+1 pen space" |
| `shared/Config/ShopConfig.luau:17` | "+25% Luck, +1 Pedestal, gold chat tag." | "+25% Luck, +1 Pen Space, gold chat tag." |
| `UI/PetsScreen.luau:80` | pill "P1" | "PEN" |
| `UI/PetsScreen.luau:124` | tab text "Pedestals" | "In Pen" (keep the tab key `Pedestals`; line 529 reads it) |
| `UI/ShopScreen.luau:39` | card icon `glyph_pedestal` | `icon_paw` |
| `UI/PetsScreen.luau:196` | pill with `glyph_pedestal` | same pill with `icon_paw` |
| `UI/PetsScreen.luau:301` | stat "Pedestal" | "Pen" |
| `UI/PetsScreen.luau:395` | "ON PEDESTAL #n" | "IN YOUR PEN" |
| `UI/IndexScreen.luau:227` | "+1 Pedestal" | "+1 Pen Space" |
| `UI/UIText.luau:35-36` | "+%d Pedestal%s" | "+%d Pen Space%s" |
| `HUDController.luau:536` | "Index reward: +1 Pedestal!" | "Index reward: +1 Pen Space!" |
| `HUDController.luau:543` | "Extra Pedestal bought!" | "Extra Pen Space bought!" |
| `UI/WorldBillboards.luau:202, 204` | see E.6 | - |
| `TutorialClient.luau:168-169` | "Pets earn Stardust at your base!", `glyph_pedestal`, target `PedestalPosition(plot, 1)` | "Pets earn Stardust in your pen!" (31 characters, limit 34), `icon_paw`, target `WorldConfig.PlotCFrame(plot) * Vector3.new(0, WorldConfig.PLOT_TOP_Y, -6)` (just inside the gate) |
| `server/Systems/HubServer.luau:794` | "That pedestal is locked" | "That pen space is locked" |
| `server/Systems/HubServer.luau:1021` | "Place a pet on a pedestal to claim your Rested Bonus" | "Find a pet for your pen to claim your Rested Bonus" |
| `server/Systems/HubServer.luau:1073` | "Every pedestal is already unlocked" | "Your pen is already full size" |

Decided by planner: reuse `icon_paw` for now. Reason: a new `icon_pen` needs art and an upload; it can follow later with `ship.py --ui`. `icon_pedestal` stays in the manifest, unused.

### E.8 Names that must not change

| Kind | Names |
|---|---|
| saved keys | `MaxPedestals`, `PlotSlots[k] = { PetUid, PendingStardust, LastTickUnix }`, `UpgradesBought["Pedestals"]`, `OwnedPets`, `EquippedPets` |
| config keys | `ShopConfig.Upgrades.Pedestals`, `ShopConfig.PassPerks.VIP.Pedestals`, `ZonesConfig ... Breakthrough.Pedestals`, `WorldConfig.PEDESTALS_PER_PLOT`, `WorldConfig.PedestalLayout`, `WorldConfig.PedestalPosition` |
| remotes | `HubAction("SetPedestals")`, `HubAction("BuyUpgrade", { Upgrade = "Pedestals" })`, reward `"Pedestal"` in `ClaimIndexReward` |
| analytics | funnel step "FirstPedestalEquip", skus "PedestalIncome" and "UpgradePedestals" |
| attributes | player `MaxPedestals`; on each part `Unlocked`, `PetSpecies`, `PetScale`, `PetSize`, `Bay`, `PetMut`, `PetRarity`, `IncomePerSec`, `Pending`, `Slot`, `PlotIndex`; client-local `ShownTop` |
| instances | `Plot_<i>`, `Pedestal_<k>`, `PedestalVisual_<k>`, `PetSocket`, `Sign`, `Fence`, `FenceWall`, `Banner`, `BannerVisual` |
| modules | `shared/PedestalPlan.luau` and its functions |

Server code changes are the three strings in E.7 and nothing else. `HubServer.syncPlot`, `autoPlace`, `collect` and the income tick are untouched.

### E.9 gate0, probes and checks

| Tool | Change | Pass rule |
|---|---|---|
| `tools/gates/gate0.luau:105, 171-200` | keep every check. Add: every `PedestalLayout` slot has `math.abs(U)` and `math.abs(V)` at most 17.5; all `Bay` equal; `WorldConfig.Pen` exists. | `GATE0 PASS` |
| `tools/pedestal_probe.py` | attributes are unchanged, so it runs as is. Change its "Expected" line: the widest pet is in slot 1. Add: count `GlowRing_` (must be 0) and `PedestalVisual_` (must be 10). | prints all 10 slots; counts right |
| `tools/ftue_probe.py` step "3_pedestal" | keep the step key. The coach text it waits for changes (E.7). | step passes |
| `tools/walk_check.py`, `screens_mid.py`, `review_play.py:131`, `review_cut.py:35`, `review_site.py:27` | update the words and any pedestal coordinates to nest or gate coordinates | they run |
| `tools/gates/fuzz_remotes.luau:73`, `Tests/ServerSoakTest.luau:356` | none | pass as before |
| new `tools/pen_probe.py` | In Play, a Server snippet fills all 8 plots: on every `Pedestal_<k>` set `Unlocked = true`, a species (cycle the 24), `PetScale = 1`, `PetRarity`, `PetMut = "None"`, `IncomePerSec = 5`. No game code. Then on the Client, for 30 s: sample each pen pet's plot-local place twice a second. | every sample has x between -19.5 and 19.5 and z between -19.5 and 19.5; no ground pet inside the banner box (x between -7 and 7, z over 16); no two near ground pets closer than 0.5 of the sum of their halves for more than 1 s; places from a second read of the same server time agree within 0.01 (the schedule is pure) |
| `python tools/hub_cost.py 30` after `pen_probe.py` filled the plots | - | client mean under 2.0 ms a frame, p95 under 3.0; PerfStats top entry for pets under 0.6 ms on the Studio PC |
| `python tools/pets_perf.py 80` | - | see F.8 |
| `python tools/build_world.py` | - | world parts at most 2,500 |
| z-fight scan (`tools/gates/zfight_scan.luau`) | - | 0 |

Owner judges by eye: does the pen look like a pen. Are 10 pets too crowded. Do big pets look right. Are the labels readable while pets move.

Risks:
- A pet path looks robotic (straight lines, even timing). Fallback: add a sideways arc to each move: offset `sin(pi * s) * 0.15 * dist` to one side, from `rnd(seed, n, 4)`.
- Two clients show different server times. `GetServerTimeNow` smooths small drift; a difference of 0.1 s is 0.5 studs at walk speed. Accepted.

---

## F. Limbs for all 24 pets

### F.1 What each pet gets

Today only seven pets have a leg part, and it is one merged piece: `Legs` on CloudPuppy, SkyUnicorn, SparkWolf, MechaDog, RainbowPegasus and LightningGriffin, `Feet` on WindBunny. The other 17 have their legs sculpted into `Body` or have none. The 24 pets have 243 parts in all, about 10 each.

Decided by planner (P7): no re-sculpt. Move the leg shape calls out of `Legs`, `Feet` or `Body` into new parts with a hinge. Reason: the same shapes in the same places give the same rest pose, bounding box, scale, `Footprint` and `SeatY`.

Decided by planner (P8): the twelve four-legged walkers get an upper and a lower part per leg. Reason: a knee that bends is what reads as a real limb when a pet leans over the camera. Birds, rabbits, the hamster and the golem get one part per leg. Four pets have no legs and stay as they are.

Part names: `LegFL`, `LegFR`, `LegHL`, `LegHR` (upper, parent `Body`, motion `"leg"`), `ShinFL`, `ShinFR`, `ShinHL`, `ShinHR` (lower, parent its `Leg`, motion `"shin"`). Two-legged pets: `LegL`, `LegR`. `L` is the side where `s > 0` in `p.sides()`, the same rule as `EarL` and `WingL`.

"Split" is the index in the leg's own point list where the lower part starts. The points are in the source file; use them, do not retype numbers.

| Pet | Source (`tools/art/pets5/`) | Legs today | Day 10 parts | Split | Pen gait, run gait |
|---|---|---|---|---|---|
| SkyChick | `s1.py` | studlib `cyl` and `spike` on Body | `LegL/R` (1 part). Hinge = top of the leg cylinder. | - | waddle, hop2 |
| WindBunny | `s1b.py` | `Feet` (both hind feet); front legs in Body | `LegHL/R` (hind foot, hinge at the heel), `LegFL/R` (hinge `pts[0]`) | - | hop4, hop4 |
| CloudPuppy | `s1b.py` | `Legs` (four 4-point limbs) | 4 legs x 2 | 1 | walk, trot |
| GoldenRobin | `s1b.py` | tibia and tarsus cylinders, toe spikes on Body | `LegL/R`. Hinge = top of the tibia. | - | air (waddle when it lands), fly |
| CloudSlime | `s2.py` | none | none | - | bounce, bounce |
| PrismFox | `s2.py` | in Body | 4 x 2. The haunch ellipsoid stays on Body. | 1 | walk, bound |
| SkyUnicorn | `s2.py` | `Legs` (5-point limbs) | 4 x 2 | 2 | walk, trot |
| RainbowPegasus | `s2.py` | `Legs`, motion "tuck", sculpted folded for flight | 4 x 2 | 2 | air, fly. It never stands: the legs paddle in an air gallop. |
| SparkWolf | `s3.py` | `Legs` | 4 x 2 | 1 | walk, trot |
| ThunderOwl | `s3.py` | feathered leg capsules on Body | `LegL/R`. Hinge = the capsule's top point. | - | air, fly |
| LightningGriffin | `s3.py` | `Legs` | 4 x 2 | 1 | both, trot or fly |
| StormDragon | `s3.py` | in Body | 4 x 2 | 1 | both, fly |
| StarHamster | `s4a.py` | sitting pose: forelegs to the chest, flat hind feet, all in Body | `LegFL/R` (arms, hinge at the shoulder end of the capsule), `LegHL/R` (feet, hinge at the heel) | - | air, float |
| MechaDog | `s4b.py` | `Legs` with joint balls and pistons | 4 x 2. The joint ball at the split goes on the upper part. Keep each piston wholly on one part. | 1 | walk, trot |
| AstroCat | `s4b.py` | in Body | 4 x 2 | 1 | both, float |
| OrbitDrone | `s4a.py` | none | none | - | air (hover) |
| AlienJelly | `s5.py` | none (six `Tentacle` parts already wave) | none | - | air (float) |
| MoonRabbit | `s5.py` | in Body | `LegFL/R` (hinge `pts[0]`), `LegHL/R` (hind foot, hinge at the heel) | - | hop4, hop4 |
| CraterGolem | `s5.py` | in Body; `ArmL/R` exist | `LegL/R`. Hinge `pts[0]`. | - | stomp, stomp |
| LunarWolf | `s5.py` | in Body | 4 x 2. The thigh ellipsoid moves with the hind upper part. | 1 | walk, bound |
| CosmicLion | `s6.py` | in Body | 4 x 2. The haunch ellipsoid stays on Body. | 1 | walk, bound |
| GalaxyShark | `s6b.py` | none (fins) | none | - | air (swim) |
| StarlightPhoenix | `s6b.py` | tarsi and toes on Body | `LegL/R` | - | air, fly |
| NebulaDragon | `s6b.py` | in Body | 4 x 2. The haunch ellipsoid stays on Body. | 1 | both, fly |

Totals: 12 pets with 8 new parts, 5 with 2, 3 with 4, 4 with none. 118 new parts, 7 old ones gone. About 354 parts, 14.75 a pet.

A Glow or Face piece that sat on `Legs` moves to the upper leg it is nearest to, one piece per leg at most. If that would add more than 4 parts to a pet, paint those cells on the leg in a bright palette key and drop the Neon piece.

### F.2 How to move a leg (`tools/art/petkit.py`, new helpers)

Three files carry their own copy of `limb` (`s1b.py:8`, `s2.py:19`, `s4b.py:30`). Put the new helpers once in `petkit.py`, which already imports `sculpt`.

```python
LIMB = ("leg", "shin")

def _collar(p, parent, c, r, pal):
    """a ball on the parent round a hinge, two cubes wider than the limb: the limb turns inside it"""
    k = r + 2 * p.pitch0
    sculpt(p, p.part(parent)).ell(tuple(c), (k, k, k), pal, keep=True)

def leg2(p, s, tag, pts, rads, pal, split=1, flat=(1, 1, 1)):
    """a two-part leg. tag "F" or "H". Leg<tag><L|R> hinges on Body at pts[0]; Shin<tag><L|R> hinges on it at
    pts[split]. Returns (upper sculpt, lower sculpt): put thigh shapes on the first, paws and claws on the second."""
    side = "L" if s > 0 else "R"
    up = p.part("Leg" + tag + side, parent="Body", motion="leg", pivot=pts[0])
    lo = p.part("Shin" + tag + side, parent="Leg" + tag + side, motion="shin", pivot=pts[split])
    up.ball, lo.ball = rads[0], rads[split]
    one = isinstance(pal, str)
    u, l = sculpt(p, up), sculpt(p, lo)
    for i in range(split):
        u.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal if one else pal[i], flat=flat)
    for i in range(split, len(pts) - 1):
        l.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pal if one else pal[i], flat=flat)
    _collar(p, "Body", pts[0], rads[0], pal if one else pal[0])
    u.ell(tuple(pts[split]), (rads[split] + 2 * p.pitch0,) * 3, pal if one else pal[split - 1], keep=True)   # knee ball
    return u, l

def leg1(p, s, tag, pivot, r, pal):
    """a one-part leg Leg<tag><L|R> hinged on Body at pivot (tag "", "F" or "H"); r = its radius there"""
    part = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=pivot)
    part.ball = r
    _collar(p, "Body", pivot, r, pal)
    return sculpt(p, part)
```

Example, CloudPuppy (`s1b.py`, the block that starts `L = p.part("Legs", motion="trot", ...)`):

```python
for s in p.sides():
    fu, fl = leg2(p, s, "F", [(0.25, -0.5, 0.86), (0.26, -0.48, 0.58), (0.26, -0.52, 0.24), (0.26, -0.55, 0.1)],
                  [0.17, 0.15, 0.13, 0.12], "P")
    hu, hl = leg2(p, s, "H", [(0.27, 0.48, 0.84), (0.28, 0.36, 0.56), (0.28, 0.58, 0.3), (0.28, 0.54, 0.1)],
                  [0.18, 0.15, 0.12, 0.12], "P")
    for y, lower in ((-0.6, fl), (0.52, hl)):
        lower.ell((0.26 if y < 0 else 0.28, y, 0.07), (0.13, 0.17, 0.08), "A")              # cocoa paw
        for dx in (-0.04, 0.04):
            lower.cut(s_box(((0.26 if y < 0 else 0.28) + dx, y - 0.17, 0.08), (0.012, 0.04, 0.05)))   # toes
```

The numbers are the ones in the file now. Only the receiving part changes. The `Legs` part and its `sculpt` are deleted.

Rules for the other 19:
- A shape between `pts[0]` and `pts[split]` goes on the upper part. Anything below goes on the lower: paws, hooves, claws, fetlock tufts.
- A big haunch or shoulder mass that sits above `pts[0]` stays on Body.
- Legs made of studlib primitives (SkyChick, GoldenRobin): make the part with `p.part("LegL" if s > 0 else "LegR", parent="Body", motion="leg", pivot=...)` and call `.cyl` and `.spike` on it in place of `B`. Set `.ball` to the cylinder radius.

### F.3 Pipeline changes

`tools/art/sculpt.py`, `emit_all` (lines 621-665). Today a face two cells deep inside another part is dropped (`_mesh`, line 474). That is right for a nod of 8 degrees. A leg swings 30 degrees and would uncover the missing faces: a hole. New rule for a limb and its parent:

```python
def _hinge_ball(v, limb):
    """cells of v's lattice inside the limb's hinge ball; hidden faces may only be dropped in here"""
    full = np.zeros(v.n, bool)
    r = getattr(limb, "ball", 0) - 1.5 * v.s
    if r > 0 and limb.pivot is not None:
        sl, m = v._raster(s_ell(tuple(limb.pivot), (r, r, r)))
        full[sl] = m
    return full
```

In the loop over `w` (line 648): when `v.part` and `w.part` are a limb and its parent (either way round, `motion in ("leg", "shin")` and `parent == other.name`), use `o = (w.g > 0) & _hinge_ball(v, limb)` in place of `o = w.g > 0`. Away from the hinge both parts keep all their faces. The collar from F.2 gives the limb a ball to turn in, so the join stays closed at every angle.

`tools/art/sculpt_pets.py`, `check` (lines 48-72):
- Lines 56-58: a missing old part named `Legs` or `Feet` is fine when the new pet has a part whose name starts with `Leg`.
- Line 65: a new part is fine when its name matches `^(Leg|Shin)[FH]?[LR]$`.
- Add: every `Shin*` part's parent is the `Leg*` with the same suffix; every limb part has `motion` `"leg"` or `"shin"`.

`tools/art/pet_tune.py` line 37: `min(1.0, want)` becomes `min(1.12, want)`. A pet that no longer fits its cap may use cubes up to 12 % bigger. At risk: CraterGolem (97.3 % of its cap now), then RainbowPegasus and StormDragon (both at `PITCH_K = 1.000`).

Triangle caps stay: 6,000 Common and Uncommon, 8,000 Rare and Epic, 9,500 Legendary, 12,000 Mythic and Secret (`sculpt_pets.CAP`). Expect 4 to 8 % more triangles per four-legged pet before tuning.

New read-only check `tools/art/limb_contract.py` (plain Python, no Blender). For each pet it compares the new `assets/models/SculptPets/<Id>.json` with `git show HEAD:assets/models/SculptPets/<Id>.json`:

| Pass rule |
|---|
| `height`, `length`, `width` within 0.08 studs of the old values |
| the limb part names are exactly those of the F.1 table |
| each limb's `pivot_roblox` lies inside its own bounding box grown by 0.3 studs |
| `tris` at or under the cap; every part under 20,000 |
| `seat_y` present and within 0.1 of the old value |

Commands, in order (Blender is `C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe`):

```
python tools/art/pet_tune.py <Id ...>                                   # paste the printed PITCH_K into petkit.py
"<blender>" -b --factory-startup -P tools/art/sculpt_pets.py -- <Id ...> lineup
"<blender>" -b --factory-startup -P tools/art/pet_seats.py -- <Id ...>   # finish() does not write seat_y
python tools/art/limb_contract.py
python tools/stud_pets_swap.py --sculpt <Id ...>                        # upload, insert, build Assets.Pets.<Id>
python tools/pet_seats_apply.py
```

The installer needs no change. It builds one MeshPart per JSON part and sets `Kind`, `Motion`, `JointParent` and the `Joint` attachment from the JSON (`tools/stud_pets_swap.py:65-104`).

### F.4 Motion code (`src/client/PetVisualController.luau`)

Data. `makeRig` (lines 325-377) builds a limb list once:

```lua
type Limb = {
	up: number, lo: number?,          -- joint indexes of the upper and the lower part
	side: number, front: boolean,     -- side from the hinge's X; front when the name's 4th letter is "F" (or the hinge is ahead of the body centre)
	hipY: number, hipZ: number,       -- hinge point in rig space (studs at the shown scale, Y up, front = -Z)
	L1: number, L2: number,           -- hip to knee, knee to foot (one-part leg: L1 = hip to foot, L2 = 0)
	up0: number, lo0: number,         -- rest directions of the two bones (radians from straight down, + = forward)
	bend: number,                     -- +1 knee ahead of the hip-foot line, -1 behind; from the rest pose
	footY: number, footZ: number,     -- rest foot point: bottom centre of the lowest part's box
	key: string,                      -- "FL", "FR", "HL", "HR", "L", "R": looks up the gait's phase
}
```

- A joint is a limb when its part name starts with `Leg`. Its `Shin` is the joint whose `JointParent` is that part.
- `bend`: the sign of `up0 - atan2(-(footZ - hipZ), -(footY - hipY))`. When the rest leg is straighter than 0.03 radians use -1 for front legs and +1 for hind legs, except `BEND = { SkyUnicorn = { F = 1, H = -1 }, RainbowPegasus = { F = 1, H = -1 } }` (a horse's knee and hock).
- Keep `legs = nm == "Legs" or nm == "Feet"` (line 343) until every pet is converted. A rig with no limb list uses the old `rig.legSwing` path.
- `rig.L` = the mean of `L1 + L2` over the limbs. `rig.limbs` is nil for the four legless pets.

Gaits:

```lua
local GAITS = {
	--          share of the cycle a foot is down, foot travel / leg length, lift / leg length, leg phase offsets,
	--          body bob / height, bobs per cycle, pitch deg, roll deg, cycles a second at leg length 1.5
	walk   = { duty = 0.65, reach = 0.75, lift = 0.14, legs = { HL = 0.00, FL = 0.25, HR = 0.50, FR = 0.75 }, bob = 0.020, bobN = 2, pitch = 1.5, roll = 2, cad = 1.9 },
	trot   = { duty = 0.50, reach = 0.88, lift = 0.20, legs = { FL = 0.00, HR = 0.00, FR = 0.50, HL = 0.50 }, bob = 0.045, bobN = 2, pitch = 2.5, roll = 1, cad = 2.6 },
	bound  = { duty = 0.35, reach = 1.06, lift = 0.26, legs = { HL = 0.00, HR = 0.08, FL = 0.45, FR = 0.53 }, bob = 0.10,  bobN = 1, pitch = 9,   roll = 0, cad = 2.4 },
	hop4   = { duty = 0.32, reach = 0.80, lift = 0.30, legs = { HL = 0.00, HR = 0.00, FL = 0.50, FR = 0.50 }, bob = 0.28,  bobN = 1, pitch = 12,  roll = 0, cad = 2.2 },
	hop2   = { duty = 0.40, reach = 0.50, lift = 0.25, legs = { L = 0.00, R = 0.00 },                         bob = 0.30,  bobN = 1, pitch = 6,   roll = 0, cad = 2.6 },
	waddle = { duty = 0.62, reach = 0.55, lift = 0.10, legs = { L = 0.00, R = 0.50 },                         bob = 0.03,  bobN = 2, pitch = 2,   roll = 7, cad = 2.4 },
	stomp  = { duty = 0.72, reach = 0.50, lift = 0.16, legs = { L = 0.00, R = 0.50 },                         bob = 0.05,  bobN = 2, pitch = 2,   roll = 5, cad = 1.2 },
}
```

Stride and speed (no foot sliding):

```lua
local stride = g.reach * rig.L / g.duty                 -- studs the body travels in one cycle
local walkSpeed = stride * g.cad / math.sqrt(rig.L / 1.5) -- longer legs step slower
local phase = (dist / stride) % 1                        -- dist = studs walked; the legs follow the ground
```

A planted foot moves back at exactly the body's speed, because the phase advances with distance and the planted travel is `reach * L` over `duty` of a cycle.
For a pen move of length `d`, fit the stride so the move ends on a whole cycle: `stride = d / math.max(1, math.floor(d / stride + 0.5))`.
CloudPuppy (leg about 1.6 studs): walk stride 1.85 studs at 3.4 studs a second; trot stride 2.8 at 7.1.

Foot path of one leg, `q = (phase + g.legs[limb.key]) % 1`:

```lua
local function footPath(g, q: number, R: number, L: number): (number, number) -- forward offset, lift
	if q < g.duty then
		return (0.5 - q / g.duty) * R, 0                     -- planted
	end
	local u = (q - g.duty) / (1 - g.duty)
	return (u * u * (3 - 2 * u) - 0.5) * R, g.lift * L * math.sin(math.pi * u) -- swinging forward, lifted
end
```

Two-part legs are solved so the foot is where the path says:

```lua
-- ty, tz: wanted foot point in the body's own frame. Returns the upper part's turn at the hip and the lower part's
-- turn at the knee, both about X (radians, + = forward).
local function solveLeg(l: Limb, ty: number, tz: number): (number, number)
	local dy, dz = ty - l.hipY, tz - l.hipZ
	local d = math.clamp(math.sqrt(dy * dy + dz * dz), math.abs(l.L1 - l.L2) + 0.02, l.L1 + l.L2 - 0.02)
	local base = math.atan2(-dz, -dy)
	local a = math.acos(math.clamp((l.L1 * l.L1 + d * d - l.L2 * l.L2) / (2 * l.L1 * d), -1, 1))
	local b = math.acos(math.clamp((l.L1 * l.L1 + l.L2 * l.L2 - d * d) / (2 * l.L1 * l.L2), -1, 1))
	local up = base + l.bend * a
	local lo = up - l.bend * (math.pi - b)
	return up - l.up0, (lo - up) - (l.lo0 - l.up0)
end
```

The wanted point: `body:PointToObjectSpace(Vector3.new(x0, l.footY + lift, l.footZ - fwd))`, where `body` is this frame's body offset (bob, pitch, roll). The feet stay on the ground while the body moves over them.
One-part legs: turn at the hip `math.atan2(fwd, L1) * 1.0`; the gait's `roll` lifts the swinging foot.
In `poseRig` (line 440-441) a limb joint uses `r = CFrame.Angles(angle, 0, 0)`. The existing line `deltas[j.i] = base * CFrame.new(j.p) * r * CFrame.new(-j.p)` already chains the knee onto the hip.

Body offset per gait (`w` = the gait's weight, 0 to 1; `H` = model height):

| Part | Formula |
|---|---|
| bob | walk, trot, waddle, stomp: `g.bob * H * w * abs(sin(pi * g.bobN * phase))`. bound, hop: `g.bob * H * w * max(0, sin(2 * pi * (phase - 0.1)))` (one arc in the air). |
| pitch | `rad(g.pitch) * w * sin(2 * pi * g.bobN * phase + 0.6)`. bound and hop: nose up at push-off, down at landing. |
| roll | `rad(g.roll) * w * sin(2 * pi * phase)`: toward the foot that is down |
| yaw sway | `rad(1.5) * w * sin(2 * pi * phase)` |

Follow-through. After `st:Step(...)` and before `poseRig`, add to the style's accent channels (they are cleared every step, `src/client/Pets/PetStyles.luau:94-112`):

```lua
st.headP += -0.6 * pitch                                  -- the head stays level while the body rocks
st.headY += math.clamp(turnRate * 0.25, -0.5, 0.5)        -- it looks into a turn first
st.tailY += -math.clamp(turnRate * 0.12, -0.4, 0.4) + 0.12 * w * math.sin(2 * math.pi * phase)
st.tailP += d.tailSpring                                  -- spring w 9, z 0.35, pushed by minus the bob speed: the tail arrives late
st.earP  += d.earSpring                                   -- spring w 14, z 0.3, pushed by minus the bob acceleration
```

Other states:

| State | Motion |
|---|---|
| start | weight `w` 0 to 1 over 0.2 s (as `gaitW` today, line 883) |
| stop | `w` 1 to 0 over 0.25 s. With the fitted stride the legs are near rest, so this reads as one last small step. |
| turn in place | body yaw eased over 0.35 s. Legs step on the spot: `phase += abs(dyaw) / (2 * pi) * 6`, `reach` 0.2, half lift. Flying and floating pets bank into the turn (roll `clamp(turnRate * 0.3, -0.35, 0.35)`). |
| idle | the part's own Motion (breathe and so on) plus a weight shift: body sideways `0.012 * H * sin(2 * pi * 0.35 * t)` and roll 1.2 degrees. The feet stay planted, so the knees give in turn. |
| sit, four legs | body offset `CFrame.new(0, -0.42 * Lhind, 0.10 * Lhind) * CFrame.Angles(math.rad(14), 0, 0)` eased over 0.5 s. All four feet stay planted: the hind knees fold. One sit in three is a lie-down: body down `0.8 * L`, front feet 0.6 L forward. |
| sit, two legs | body down `0.45 * L`, pitch -8 degrees |
| sit, no legs | slime flattens to 0.7 height; drone, jelly, shark sink to 0.6 of their hover height |
| fly | legs tucked: upper -30 degrees, lower folded 60. Wings beat faster while moving (the wing accent `wingR`). Body bob on the beat. |
| float (jelly, drone, hamster, cat) | hover bob; the body tilts 8 degrees toward the move; hamster and cat paddle their legs slowly (plus or minus 12 degrees at 1 Hz) |
| bounce (slime) | squash and stretch tied to distance: `phase = dist / stride`, height scale `1 + 0.18 * sin(2 * pi * phase)`, forward lean on the stretch |
| swim (shark) | body yaw wave `rad(6) * sin(2 * pi * phase)`, tail opposite and late (`tailY`), fins bank |

Reduced Motion: `poseRig` writes no joint motion, as today. In the pen the pets sit (P13). In the cutscene pets stand, turn their heads and wag, but do not hop or run.

### F.5 `PetStyles` (`src/client/Pets/PetStyles.luau:1303-1344`)

`ROLE` maps `Legs` and `Feet` to `R_LEGS`. In `RoleOf` add: a name that starts with `Leg` is `R_LEGS`; a name that starts with `Shin` is 0. A trick that used `legsP` then swings every upper leg at its own hip. Keep the `Legs` and `Feet` entries until all pets are in.

### F.6 Where the gaits are used

| Place | Change |
|---|---|
| pen | section E.4 |
| follower (`stepFollower`, line 1131) | its own ground distance drives the phase. Pen gait under `1.35 * walkSpeed`, run gait above. The player runs at 28 studs a second: if the step rate would pass 3.2 a second, lengthen the stride instead (reach up to 1.5 times). Some slide at a full sprint is accepted. |
| Day 9 ground reveal (`gaitCF`, line 880) | keeps working: `SetRevealGait` gives `dist`. Replace the old `GAITS` table (lines 733-745) with a species table of `{ pen, run }` gait names from F.1 and let `gaitCF` call the new code when `rig.limbs` exists. |
| wake-up cutscene | new calls below |

New calls for the cutscene (same file):

```lua
function M.SetRevealPose(model: Model, pose: string, seconds: number?)        -- "stand" | "lean" | "perk" | "hop" | "nuzzle" | "sit"
function M.SetRevealLook(model: Model, target: Vector3?)                      -- the head follows a world point (nil = stop)
function M.RevealWalkTo(model: Model, to: Vector3, speedMul: number?): number -- walks or flies there with its gait; returns the seconds it takes
```

| Pose | What it is |
|---|---|
| stand | rest, weight shift |
| lean | body pitched nose-down 28 degrees about the front feet, `headP = -0.5`, front feet planted, hind legs straighter. Flying pets: hover, pitched 35 degrees down. |
| perk | `headP = 0.2`, ears up (`earP`), one quick tail lift |
| hop | one jump: up `0.3 * H` over 0.35 s, legs tucked in the air, a 0.1 s squash on landing |
| nuzzle | head toward the look target, `headR = 0.2`, tail wag at twice the rate |
| sit | as F.4 |

`SetRevealLook` clamps to 50 degrees of yaw and 35 of pitch and eases at rate 8.

### F.7 Cost

- Limb maths runs only for near and mid pets. One two-part leg costs one square root, two `acos`, one `atan2` and one point transform.
- A full hub is section E.5.
- Drawing. Day 6 measured 80 pets in view: draw calls 101 to 574, triangles 115,584 to 726,992, 60 frames a second on the Studio PC (`qa/pets_v5/perf.json`). With 46 % more parts expect about 790 draw calls. Triangles stay within the caps.

### F.8 Checks for F

| Check | Tool | Pass rule |
|---|---|---|
| build contract | `sculpt_pets.py` output, `limb_contract.py` | `CONTRACT OK` for all 24; every rule in F.3 |
| looks, rest pose | `qa/` views sheets from `sculpt_pets.py`, `python tools/pets_probe.py`, `python tools/lineup_shot.py Pets d10` | by eye: same animal as Day 9, no gaps at hips and knees |
| every trick still runs | `python tools/pet_tricks_probe.py` | PASS for 24 species x 2 mutations |
| gaits | new `tools/pet_gait_probe.py`. Client, in Play. For each pet: build it, walk it 20 studs at its pen gait and its run gait through a Studio-only `PVC.QAGait(model, gait, dist)`, read each foot's lowest point 60 times over 2 cycles. Save 4 phases per pet to `qa/d10_gaits/<Id>.png`. | limb count matches F.1; no NaN; while a foot is planted it moves less than 0.05 studs (two-part legs) or `0.25 * L` (one-part legs); no foot more than 0.05 below the ground; each knee turns the same way as in its rest pose |
| draw cost | `python tools/pets_perf.py 80` | draw calls at most 850; triangles at most 760,000; frame rate at least 57 on the Studio PC |
| script cost | `python tools/hub_cost.py 30` with one full plot | client mean under 2.0 ms |

Owner judges by eye: the gait sheets and a walk round a full pen. Does each animal move like that animal. Any hole at a hip.

Risks and fallbacks:
- A pet does not fit its triangle cap even at `PITCH_K` 1.12. Fallback: one part per leg for that pet (`leg1` with all the shapes).
- A hole shows at a hip at full swing. Fallback: raise that leg's collar by one more cube, or lower the gait's `reach` for that pet.
- Draw calls on phones. Fallback: beyond 90 studs, hide the `Shin` parts' Face and Glow extras (`LocalTransparencyModifier = 1`) and, if still too many, do not show pets of plots beyond 170 studs.

---

## G. The character

### G.1 What drives the body where

| Where | Local player | Other players |
|---|---|---|
| hub: walk, run, idle, jump, fall | default Roblox animations (the `Animate` script). Wings by `WingMotion`. | the same; default animations replicate |
| hub: looking at pets | procedural head turn on top of the default idle (G.6) | not shown |
| launch pad crouch | procedural, exists (`FlightClient.stepPose`, "crouch", lines 372-389) | not shown today; stays so |
| flight | procedural, exists (lines 391-416). Day 10 adds the beat, climb and turn terms (G.3). | new: `BodyMotion` (G.5) |
| stall, 0.45 s | procedural: flight pose blends to `fallGasp` | `BodyMotion` |
| fall, 3 s | procedural (G.4) | `BodyMotion`: `fallReach` |
| lying, waking, sitting up, standing, greeting | procedural (G.4) | not seen: the lander is alone at its set |

Nothing in the cutscene uses a Roblox animation asset. Reason: the body is in `PlatformStand` the whole time, the poses must work on R15 and R6, and there is no upload step.

### G.2 One shared pose module

Today `FlightClient` (lines 139-143, 334-417) and `CutsceneClient` (lines 375-478) each carry a copy of the motor table and the write loop. Move it into a new `src/client/Flight/BodyPose.luau`:

```lua
export type Pose = { [string]: Vector3 } -- kind -> (x, y, z) in radians. Root also uses "RootDrop" = Vector3.new(drop, 0, 0)
export type Rig = { char: Model, motors: { Motor6D }, q: { CFrame }, qi: { CFrame }, kinds: { string }, knees: boolean, drop: number }

function BodyPose.Bind(char: Model): Rig?                       -- finds the motors by name, R15 and R6
function BodyPose.Apply(rig: Rig, pose: Pose, w: number, add: Pose?) -- blends each joint toward the pose by w; add = extra angles on top
function BodyPose.Mix(a: Pose, b: Pose, t: number, out: Pose): Pose
function BodyPose.Release(rig: Rig)                             -- Transform = identity: the Animator takes the joints back
BodyPose.POSES = { ... }                                        -- the tables of G.4, written in degrees, converted once
```

Kinds and motor names:

| Kind | R15 motor | R6 motor |
|---|---|---|
| `LArm`, `RArm` | `LeftShoulder`, `RightShoulder` | `Left Shoulder`, `Right Shoulder` |
| `LElbow`, `RElbow` | `LeftElbow`, `RightElbow` | none |
| `LLeg`, `RLeg` | `LeftHip`, `RightHip` | `Left Hip`, `Right Hip` |
| `LKnee`, `RKnee` | `LeftKnee`, `RightKnee` | none |
| `Neck` | `Neck` | `Neck` |
| `Waist` | `Waist` | none |
| `Root` | `Root` (in LowerTorso) | `RootJoint` (in HumanoidRootPart) |

- A pose may still give `Elbow` or `Knee`; it then applies to both sides. The old tables keep working.
- The write is the one both files use today: `m.Transform = m.Transform:Lerp(qi * R * q, w)` with `q = m.C0.Rotation`. `R` is in the parent part's space: X right, Y up, Z back. A positive X turn swings a hanging limb forward and tips a part that stands on the joint backward.
- `Root`: `R = CFrame.new(0, -drop * rig.drop, 0) * CFrame.Angles(x, y, z)`. The same write then turns the whole body about the hip joint and lowers the hips. The HumanoidRootPart does not move.
- `rig.drop` = how far the hips come down to lie on the ground: `standY + m.C0.Position.Y - torsoHalfDepth - 0.05`, with `standY = (if R15 then hum.HipHeight else 2) + root.Size.Y / 2` and `torsoHalfDepth` = half the Z size of `LowerTorso` (R15) or `Torso` (R6).
- Sign check for the builder: `Root` x = +90 must lay the body on its back, face up, head toward the HumanoidRootPart's back. This matches the stall, which leans back with a positive X turn (`fallCF`, `CutsceneClient.luau:362`).

`FlightClient.stepPose` and `CutsceneClient.ridePose` call the module. Their own `POSE_KIND`, `RIDE_KIND`, bind and stop code goes. The existing pose values move into `BodyPose.POSES` unchanged (`crouchPad`, `flight`, `brace`, `sit`, `stand`, `crouch`, `rest`).

### G.3 Flight (local player)

Base pose `flight` is today's (radians): arms `(-0.45, 0, -+0.3)`, elbows `0.25`, legs `(-0.15, 0, -+0.08)`, knees `-0.3`, neck `0.55`, waist `0.1`.

Added each frame through `Apply`'s `add` table. `f, w, amp` come from `State.Beat` (C.6). `b = State.Tilt.Roll / math.rad(18)`, `p = State.Tilt.Pitch / math.rad(9)`, `yaw = State.Tilt.Yaw`.

| Joint | Extra (degrees) | Why |
|---|---|---|
| Root | offset `hrp.CFrame:VectorToObjectSpace(CorridorMath.UP * (-amp * f * w))`, pitch `1.5 * -f * w` | the body rides the wing beat |
| Waist | x `+3 * -f * w`; z `7 * b` (today's turn roll) | the chest lifts on the downstroke |
| Neck | x `-1.5 * -f * w`; y `1.5 * yaw` (capped at 20) | the head stays level and looks into the turn |
| LArm, RArm | x `+4 * f * w`; z spread `3 * -f * w` | the arms trail the beat |
| LLeg, RLeg | x `+3 * f * w`, plus today's wind flutter and turn lean | the legs trail the beat |
| LKnee, RKnee | x `-14 * max(0, p)` | knees tuck in a climb |
| LArm, RArm | x `-6 * max(0, p) + 11 * max(0, -p)` | arms back in a climb, reaching forward in a dive |

Stall (0.45 s, `stepDive`, line 1124): blend from `flight` to `fallGasp` with the stall's own ease `e`.

Reduced Motion: `State.Beat` is nil and `State.Tilt` is zero, so only the base pose shows. The wind flutter is already off (lines 393-394).

### G.4 Cutscene poses

Degrees. Each cell is `x, y, z`; one number means x only; `-` means 0. `Root` is `x / drop`.

| Pose | Root | Waist | Neck | LArm | RArm | LElbow | RElbow | LLeg | RLeg | LKnee | RKnee |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `fallGasp` | - | 12 | 25 | 120, 0, -50 | 135, 0, 45 | 25 | 25 | 35, 0, -18 | -10, 0, 12 | -40 | -15 |
| `fallReach` | - | -10 | -20 | 78, 0, -28 | 86, 0, 34 | 22 | 30 | 52, 0, -14 | 40, 0, 16 | -38 | -52 |
| `fallBrace` | - | -22 | -28 | 110, 0, 20 | 105, 0, -18 | 95 | 95 | 75, 0, -8 | 68, 0, 8 | -80 | -80 |
| `lie` | 90 / 1 | 4, 0, 3 | -8, 18, 0 | -5, 0, -35 | -5, 0, 50 | 12 | 20 | 4, 0, -10 | 25, 0, 12 | -6 | -45 |
| `headUp` | 82 / 1 | -10 | -30 | -20, 0, -25 | -20, 0, 30 | 35 | 35 | 4, 0, -10 | 25, 0, 12 | -6 | -45 |
| `sitUp` | 22 / 1 | -18 | 10 | -38, 0, -18 | -38, 0, 18 | 8 | 8 | 83, 0, -10 | 98, 0, 8 | -30 | -60 |
| `lookBack` | 22 / 1 | -10, 28, 0 | 5, 60, 0 | -38, 0, -18 | 30, 0, 10 | 8 | 40 | 83, 0, -10 | 98, 0, 8 | -30 | -60 |
| `kneel` | -12 / 0.55 | -14, 10, 0 | 12, 25, 0 | 25, 0, -15 | 45, 0, 8 | 30 | 55 | -5, 0, -6 | 75, 0, 6 | -100 | -95 |
| `stand` | - | - | -4 | 5, 0, -8 | 5, 0, 8 | 12 | 12 | - | - | -4 | -4 |
| `greetLow` | -14 / 0.18 | -12 | -16, 0, 6 | 12, 0, -12 | 62, 0, 6 | 25 | 28 | 28, 0, -6 | 22, 0, 6 | -50 | -42 |
| `greetHigh` | 4 / 0 | 6 | 22 | 8, 0, -10 | 150, 0, 14 | 15 | 20 | - | - | -4 | -4 |

Notes on the numbers:
- `sitUp`: the body leans back 22 degrees on its hands. A leg on the ground then needs a hip turn of 68. A knee bent by K lifts the thigh by K / 2, so the hips read 68 + 15 and 68 + 30 for knees of 30 and 60. The feet stay on the ground.
- `lie`: the right knee is up a little (hip 25, knee 45) so the foot does not sink into the ground.
- `kneel`: left knee on the ground, right foot planted. The classic way up.
- R6 has no elbows, knees or waist. Use these in place when `rig.knees` is false: `sitUp` legs `68, 0, -8` and `68, 0, 8`; `kneel` root `-8 / 0.25`, legs `-30, 0, -6` and `55, 0, 6`; `lie` right leg `4, 0, 12`.

Moving layers on top (the `add` table):

| When | Layer |
|---|---|
| fall 0.35 to 1.3 s | flail: arms x `+-55 * sin(2 * pi * 2.2 * t)` (left and right half a cycle apart), z `+-15 * sin(2 * pi * 1.4 * t)`; legs x `+-35 * sin(2 * pi * 1.8 * t)`; knees `+-30 * sin(2 * pi * 1.8 * t + pi / 2)`; neck x `10 * sin(2 * pi * 1.1 * t)`, y `20 * sin(2 * pi * 0.7 * t)`; waist x `8 * sin(2 * pi * 1.3 * t)`. Strength falls from 1 to 0.25 over the span. |
| fall 1.3 s on | drag flutter: every limb x `+-4 * sin(9 * t + k)` |
| lying | breathing: waist x `1.5 * sin(2 * pi * 0.25 * t)` |
| after `sitUp` | groggy head shake: neck y -22, +18, 0 over 0.3 s |
| `greetLow` | stroking: right elbow `+10 * sin(2 * pi * 3 * t)`, two to three strokes. Neck y turns to the pet (capped at 50). |
| `greetHigh` | wave: right elbow `+18 * sin(2 * pi * 3 * t)` |
| standing still | waist x `1.2 * sin(2 * pi * 0.3 * t)`, root z `1.5 * sin(2 * pi * 0.17 * t)`: breathing and a weight shift |

Whole-body rotation in the fall (replaces `fallCF` for the Wake style; the result goes to `fc.SetHold`):

```lua
-- t = seconds since the fall began. Decided by planner: half a turn onto the back, no somersaults.
-- Reason: the face and wings stay readable, and it ends in the pose the player wakes in.
local function wakeFallRot(t: number, yaw0: number, reduced: boolean): CFrame
	if reduced then
		return CFrame.Angles(0, yaw0, 0) * CFrame.Angles(math.rad(90), 0, math.rad(5) * math.sin(t * 1.3))
	end
	local back = math.rad(35 + 55 * smooth(math.clamp((t - 0.35) / 0.95, 0, 1))) -- from the stall's 35 to flat on the back by 1.3 s
	local wob = math.rad(6) * math.sin(t * 5.1)
	local roll = math.rad(15) * math.sin(t * 2.3) * math.exp(-t * 0.5) + math.rad(8) * math.sin(t * 3.8)
	return CFrame.Angles(0, yaw0 + math.rad(20) * t, 0) * CFrame.Angles(back + wob, 0, roll)
end
```

Pose timeline (`t` = seconds since the fall began; section I has the full beat table):

| t | From, to | Easing | Also |
|---|---|---|---|
| -0.45 to 0 | `flight` to `fallGasp` | the stall's smoothstep | wings "flare" |
| 0.35 to 1.3 | `fallGasp` to `fallReach` | smoothstep | flail layer; wings "trying to flap" |
| 1.3 to 2.4 | hold `fallReach` | - | drag flutter |
| 2.4 to 2.8 | `fallReach` to `fallBrace` | ease out quad | - |
| 3.3 | snap to `lie` under black | - | `State.WakePose = "lie"` |
| 5.9 to 6.2 | `lie` to `headUp` | ease out cubic | the head leads |
| 6.0 to 6.7 | to `sitUp` | ease in-out cubic; Root x passes 22 to 18 and settles (a small overshoot) | pets pull back |
| 6.7 to 7.0 | head shake | - | not with Reduced Motion |
| 6.85 to 7.1 | `sitUp` to `lookBack` | ease out quad | sees the pets |
| 7.1 to 7.4 | to `kneel` | ease in-out quad | the HumanoidRootPart turns 0 to 90 degrees |
| 7.4 to 7.8 | to `stand` | ease out back, overshoot 1.08 | turns 90 to 180; `State.WakePose = "shake"` at 7.6 |
| 7.8 to 8.7 | to `greetLow` or `greetHigh` (0.25 s in), hold, back to `stand` (0.2 s out) | ease out quad | `greetHigh` when the pet's head is more than 5.5 studs up |

Reduced Motion: the same poses with plain ease in-out, no overshoot, no flail, no head shake, no stroking.

### G.5 Other players: `src/client/Flight/BodyMotion.luau` (new)

Started from `FlightClient.Start` next to `WingMotion` (line 1537 on). Runs in `RunService.PreSimulation`, wrapped as PerfStats "BodyMotion". For each other player within 150 studs:

| Their state | What is written on their character, locally |
|---|---|
| attribute `ActiveState == "Flying"` | `flight` pose plus the G.3 beat terms from `WingMotion.BeatOf(plr)`; turn roll from `-hrp.CFrame.RightVector.Y` |
| `"Landing"` and falling faster than 15 studs a second | `fallReach` plus drag flutter |
| anything else | `BodyPose.Release` once |

Bind once per character, release on a state change or respawn. At most 7 players x 11 joints a frame. With Reduced Motion: base poses only.

### G.6 Hub extras (below the cut line, section J)

- Look at pets. When the local character stands still and a pen pet or its follower is within 14 studs, the head turns to it: neck y within 55, x within 20, eased at rate 6. Written after the Animator. Keep the Animator's own value as the base so it never drifts: `local cur = m.Transform; if cur ~= lastOut then base = cur end; lastOut = base * look; m.Transform = lastOut`.
- Greet. Standing still within 6 studs of your follower for 1.5 s: the pet does "perk" and "hop" (F.6) and the character does a short `greetLow`. Once per 20 s.

### G.7 Checks for G

| Check | Tool | Pass rule |
|---|---|---|
| nothing broke in flight and reveal | `python tools/ship.py --flight --reveal` | no script errors; `ground_probe.py` still passes with `RevealStyle = "Ground"` |
| R15 and R6 | new `tools/pose_probe.py`: on an R15 and an R6 test character, apply every pose in `BodyPose.POSES` at weight 1 and read the part positions | no NaN; in `lie`, `sitUp` and `kneel` no foot or hand lower than 0.35 studs under the ground plane; head above the hips in `sitUp`, `kneel`, `stand`; after `Release` every `Transform` is identity |
| other players | `python tools/ship.py --soak` (2 players) and one capture of player 2 seen from player 1 in flight | no errors; the other flyer's arms are swept back (shoulder x under -15 degrees) |

Owner judges by eye: the fall, the sit-up and the stand in the cutscene clips. Does the body read as a person, not a board.

Risk: the stand-and-turn clips the wings through the ground or the pets. Fallback: lift the hips 0.2 studs in `kneel`, and move the pets 1 stud further back before the turn.

---

## H. Six wake-up sets

Owner: the player wakes "in another location, fully built", with "a background, foreground and main scene", a "separate area fit for each themed area".

Decided by planner (P9): each set is built on the client from library assets, on top of the Day 9 landing isle. Reason: `LandingGround` already makes a themed ground per section from parts, cached per section, with no world budget and no streaming (`src/client/Pets/LandingGround.luau:46-141`). Its frame is the one we need: origin on the grass, -Z toward the pets, +X camera right.

Decided by planner (P10): the real character goes to the set through the existing `FlightClient.SetHold` (line 1397). Reason: wings, poses and what other players see all keep working. A clone would need its own wings and pose driver.

### H.1 Where and how

New file `src/client/Pets/WakeSets.luau`:

```lua
function M.Prepare(zoneId: number)                          -- builds that section's set once, spread over 3 frames; cached
function M.Show(zoneId: number, cf: CFrame, reduced: boolean) -- LandingGround.Show(zoneId, cf.Position, cf.LookVector), then the dressing at cf
function M.Step(dt: number)                                 -- ambient motion, about 15 Hz
function M.Hide()                                           -- parents both to nil; LandingGround.Hide()
```

New in `src/shared/Config/WorldConfig.luau`:

```lua
-- the wake-up set of the player on this plot: far behind the hub, one spot per plot so two players never share one
function WorldConfig.WakeSpot(plotIndex: number): CFrame
	return CFrame.new((plotIndex - 4.5) * 400, 700, 2600) * CFrame.Angles(0, math.pi, 0)
end
```

- Behind the hub means +Z. The corridor leaves the hub toward -Z and ends near (0, 1397, -3896). The Day 2 stage used (0, 600, 3200).
- The half turn makes the set's -Z (pets and background) point away from the hub and corridor. The wide shots look that way, so neither is in view.
- 400 studs between plots. Another player's character at the next spot is far smaller than the scenery.
- Storage: nothing is stored in the place. Sources are the templates under `ReplicatedStorage.Assets`, found with `assets:FindFirstChild(name, true)` as `LandingGround` does (line 99). They are on every client already, and the section's own meshes were on screen in the flight.
- Every clone: `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`. `CastShadow = true` only for the bed and mid layers.
- No local lights in the first 4 seconds. Use Neon and the section's sun. A lamp may fade its light in from 0 after 6.5 s.
- Build: `Prepare` is called at the start of the fall (the zone is `State.Run.ZoneId`), so the 3 seconds of falling cover it. Six cached sets are about 700 instances parented to nil.
- Getting there: at 3.3 s, under full black, `fc.SetHold(spot)`, camera cut with `Snap = true`. Getting back: black, then the server's `returnToHub` (`FlightServer.luau:288-305`), then fade in. Both jumps are under black.
- Streaming. The place has `StreamingEnabled` (`Build.luau:103`). To stop a pause at the far spot:
  - Server, in `FlightServer.land` right after `remoteReveal:FireClient` (line 442), when the style is Wake and a pet was rolled: `task.spawn(function() pcall(function() player:RequestStreamAroundAsync(WorldConfig.WakeSpot(plot).Position, 3) end) end)` with `plot = player:GetAttribute("AssignedPlotIndex")`.
  - Client, for the length of the cutscene: `GuiService:SetGameplayPausedNotificationEnabled(false)`, and back to true in `cleanup` and `Abort`.
  - Not verified: the place's `Workspace.StreamingIntegrityMode`, `StreamingMinRadius` and `StreamingTargetRadius` are Studio settings, not in code. Read them once (step 7 in J).
- Sky and light: the section's skybox, clock and colour grade stay on. They follow `State.FlightState`, not the character's place (`CorridorVFXClient.luau:752-776`), and the state is "Revealing" until the hub.

### H.2 Layers of every set

Set frame: origin = where the player lies. Ground top y = 0. -Z = background. Camera for the wide shot at +Z and +X.

| Layer | Distance from the origin | What it is for |
|---|---|---|
| bed | 0 to 6 | where you landed: soft, themed, readable from above |
| main scene (mid) | 6 to 35 | props that say which section this is. Includes the isle's own `DRESS` props (trees, monoliths) at x 33 to 39. |
| foreground | at +Z 7 to 10, near the wide camera | 2 or 3 pieces that frame the shot, blurred by the depth-of-field effect (I.6) |
| background | 170 to 300 on the -Z side | three of the section's wall meshes as a horizon bowl, sunk so their tops stand 170 to 210 above the ground |
| sky pieces | 180 to 450 | landmarks and clouds; some drift |

The three wall meshes stand at (-200, -120, -170), (0, -120, -260), (200, -120, -170), each turned so its detailed face looks at the origin. `Corridor.luau:961-1010` shows the turn that puts the front toward the flight line.

### H.3 The six sets

Positions are `x, z` on the ground unless a `y` is given. `s` = scale.

**1. Breeze Valley: meadow hilltop**
- Bed: a pressed-grass oval (part 7 x 0.1 x 9, lighter than the ground). A ring of 14 flower parts (white, yellow, pink discs 0.6 to 1.0 wide) and grass tufts within 4.5 studs. Six loose white feather parts.
- Main scene: `VoxTree` at (-9, -14, s 1.1) and (11, -18, s 1.3). `Hedge` at (-14, -6) and (15, -9).
- Foreground: `VoxTree` at (10, 9, s 0.8) on the right edge. Eight tall grass blades (parts 0.2 x 2.2 x 0.05, tilted) at x 4 to 7, z 7 to 9. `Planter` at (-8, 8).
- Background: `ValleyCliff` x 3. `VoxIslandBig` at (-140, 60, -210, s 1.5). `VoxIsland` at (120, 90, -180). `FlatCumulus` x 4 at y 40 to 90, z -60 to -160, drifting 1.2 studs a second.
- Ambient: `vfx_petal` drifting across, rate 4. Sparse `vfx_twinkle_fb`.
- Sound bed: `AmbienceHub` (birds) at volume 0.25.
- About 24,000 triangles with the isle's trees.

**2. Rainbow Cloudlands: cloud garden**
- Bed: `FlatCumulus` (s 0.55) sunk 60 % into the ground as a cushion. Three `VoxBall` puffs (s 0.5) round it. Pastel petals.
- Main scene: `VoxTreePink` at (-10, -15, s 1.1) and (12, -17, s 1.25). `LayeredDeck` at (0, 2, -30, s 0.8).
- Foreground: `WispyRibbon` at (6, 1.5, 9, s 0.35). `VoxTreePink` at (-9, 9, s 0.75).
- Background: `CumulusWall` x 3. `RainbowArch` at (0, -30, -230). `StarRing` x 2 high up.
- Ambient: pink `vfx_petal`, `vfx_twinkle_fb`, slow cloud drift.
- Sound bed: `AmbienceHub` at 0.2.
- About 17,000 triangles.

**3. Thunder Spire: storm ledge**
- Bed: a scorched disc (dark part 9 wide), a grey-green moss oval, five broken feather parts, four thin cyan Neon cracks.
- Main scene: `LightningMonolith` at (-11, -16, s 0.45). `TeslaCoil` at (12, -14, s 0.4). `BasaltSpire` at (-16, -24, s 0.5) and (17, -26, s 0.6).
- Foreground: `BasaltSpire` at (9, 8, s 0.28). `StormAnvil` at (-10, 6, 10, s 0.3) as a low wisp.
- Background: `StormWall` x 3. `StormCitadel` at (90, 20, -200, s 2.2). `StormIsle` at (-120, 40, -190, s 1.6). `StormAnvil` x 3.
- Ambient: light `vfx_raindrop` (it falls toward the camera in the first-person view). `vfx_spark` at the coil. A soft glow behind the walls every 5 to 9 s, fading in and out over 0.5 s. No hard flash.
- Sound bed: `WindLoop` at volume 0.12, pitch 0.7.
- About 20,000 triangles.

**4. Starlight Orbit: station deck**
- Bed: an octagon plate (dark steel part 12 x 0.3 x 12) with a cyan Neon ring 9 wide. `Crates` at (-5, -4) and (5, -5). A folded gold blanket (one part).
- Main scene: `StationModule` at (-13, -18, s 0.6). `OrbitBeacon` at (12, -15, s 0.5) and (-18, -28, s 0.6). `LampPost` at (-7, -9) and (7, -9).
- Foreground: a railing along z = 8 (three posts and a rail, parts). An `OrbitBeacon` base at (10, 9, s 0.3).
- Background: `OrbitHull` x 3. `FacetedPlanet` at (-160, 120, -420, s 5) low on the horizon. `TrussRing` at (0, 40, -260, s 1.2). `StarRing` x 3.
- Ambient: beacon Neon colours breathe over 2 s. Sparse `vfx_star4` dust.
- Sound bed: `WindLoop` at 0.08, pitch 0.55 (a low hum).
- About 18,500 triangles.

**5. Lunar Crater: crater floor**
- Bed: a shallow crater: ten grey rim rocks (parts 1 to 2 studs) on a 6 stud ring, a pale dust oval. Three `Pickup_Moonstone` (s 0.8) on the rim.
- Main scene: `RuinPillar` at (-11, -15, s 0.55) and (13, -19, s 0.7). `MoonTempleArch` at (0, -30, s 0.7). `LunarAsteroid` at (-17, -9, s 0.4) and (16, -6, s 0.35).
- Foreground: `LunarAsteroid` at (8, 8, s 0.3). A `RuinPillar` stump at (-9, 9, s 0.3).
- Background: `CraterRim` x 3. `FacetedPlanet` at (120, 160, -400, s 6): the home planet in the sky. `LunarAsteroid` x 4 floating far off. One `CrystalComet`.
- Ambient: slow `vfx_dust` motes that rise. Twinkles.
- Sound bed: none. Silence fits.
- About 14,500 triangles.

**6. Zodiac Nebula: crystal garden**
- Bed: five small `CryoShard` (s 0.18 to 0.3) on a 5 stud ring, leaning out. A magenta Neon disc (transparency 0.6) under the player. Three `Pickup_FallenStar` (s 0.7).
- Main scene: `CrystalPagoda` at (-13, -20, s 0.55). `GalaxyMonolith` at (14, -22, s 0.45). `CryoShard` at (-8, -10, s 0.6), (9, -12, s 0.7), (0, -16, s 0.5).
- Foreground: `CryoShard` at (9, 8, s 0.45). `CrystalComet` at (-8, 3, 9, s 0.5).
- Background: `NebulaCrag` x 3. `ArmillaryRing` at (0, 60, -280, s 1.1), turning 3 degrees a second. `SkyTemple` at (-150, 30, -230, s 1.4). `VoidRift` at (130, 80, -210, s 2).
- Ambient: slow `vfx_nebula` wisps. `vfx_twinkle_fb`.
- Sound bed: `WindLoop` at 0.08, pitch 0.5.
- About 24,000 triangles.

All asset names are real: `Assets.Props` and `Assets.CorridorProps` in the place, listed in `assets/models/inserted.json`. A missing asset is skipped, as in `LandingGround`.

### H.4 Data format and budget

```lua
-- one row per clone: asset, x, y, z, yaw degrees, scale, layer ("bed" | "mid" | "fore" | "back" | "sky"), drift studs/s (optional)
local DRESS: { [number]: { { any } } } = { [1] = { { "VoxTree", -9, 0, -14, 20, 1.1, "mid" }, ... }, ... }
-- parts made in code: a function per section that adds the bed pieces, grass, rocks, railing
local BED: { [number]: (m: Model, zone: any) -> () }
-- particles: texture key, rate, box size, offset, colour
local AMBIENT: { [number]: { { any } } }
```

| Budget per set | Limit |
|---|---|
| instances in the dressing model | 90 |
| triangles from library meshes, with the isle's own props | 25,000 |
| particle rate, all emitters | 12 a second |
| build time | under 8 ms a frame, over 3 frames |

In the wake-up view the corridor is far away. The scene is the set (25,000), up to 4 pets (at most 48,000) and the character. That is under half of the flight's 143,000 mean (`docs/DAY9_BUILD_LOG.md:22`). The flight itself draws nothing new.

### H.5 Checks for H

A Studio-only seam: the player attribute `QAWakeSet = <zone>` makes `WakeSets` show that set at the player's spot and puts the camera on the wide shot; `0` hides it.

New probe `tools/wake_sets_probe.py`. For zones 1 to 6 on `pc_16x9` and `phone_20x9`: show the set with `QASection` (the existing lighting seam) and `QAWakeSet`, capture three views (first person looking up, the wide shot, the two-shot) to `qa/d10_sets/z<zone>_<view>_<device>.png`, and read counts.

| Pass rule |
|---|
| the dressing model has 90 instances or fewer; summed `MeshPart` triangles are 25,000 or fewer (from `inserted.json` counts) |
| `Player.GameplayPaused` is false for the whole run |
| in the wide shot, `WorldToViewportPoint` of the `HubIsland` pivot is off screen or behind the camera |
| after `QAWakeSet = 0`: no `WakeSet` or `LandingGround` model in workspace; instance counts back to the start |
| z-fight scan of the shown set: 0 |
| client frame time while the set shows: mean under 2.0 ms script time (`hub_cost` method) |

Owner judges by eye: the 36 captures. Does each set read as its section. Is the bed a place you would land. Is the foreground too much on a phone.

Risks:
- "Gameplay Paused" at the far spot. Fallback: put `WakeSpot` at (x, 700, 900), inside the default 1,024 stud target radius of the hub, and keep the half turn.
- The wall meshes look flat as a horizon. Fallback: scale them 1.4 and move them to 340.

---

## I. The new cutscene

Owner: a longer fall of about 3 seconds, then the player fades out and wakes up surrounded by the new pets, first through their own eyes. The rarity and the "1 in N" fade in while waking. The camera pulls out, the character sits up and stands. About 9 seconds. A tap jumps to the wake-up.

### I.1 Switch and server budget

`src/shared/Config/PetsConfig.luau`:

```lua
PetsConfig.RevealStyle = "Wake" -- "Wake" (Day 10) | "Ground" (Day 9) | "Aerial" (Day 3; Ground with a plunge of 0)
PetsConfig.Wake = { Fall = 3.0, Fade = 0.3, Black = 0.6, Open = 2.0, Rise = 1.9, Greet = 0.9, PerExtraPet = 0.9 }
```

Add `WakeSeconds` to each entry of `PetsConfig.Rarities`: seconds from stamina 0 to the summary, one pet.
Base = 0.45 stall + 3.0 + 0.3 + 0.6 + 2.0 + 1.9 + 0.9 = 9.15.

| Rarity | Reveal tier | Set-piece extra | `WakeSeconds` | Day 9 (`RevealSeconds` + plunge 1.6) |
|---|---|---|---|---|
| Common | Pop | 0 | 9.15 | 6.9 |
| Uncommon | Pop | 0.3 | 9.45 | 7.4 |
| Rare | Pop | 0.8 | 9.95 | 8.2 |
| Epic | Pop | 1.5 | 10.65 | 9.1 |
| Legendary | GoldBeam | 3.5 | 12.65 | 11.8 |
| Mythic | DarkOrbit | 5.0 | 14.15 | 14.0 |
| Secret | Blackout | 6.5 | 15.65 | 15.7 |

`RevealSeconds` and `RevealPlunge = 1.6` stay for the two old styles.

`src/server/Systems/FlightServer.luau`, `revealSeconds` (line 318):

```lua
local function revealSeconds(rolled: { any }): number
	local style = PetsConfig.RevealStyle
	if style == "Wake" and #rolled > 0 then
		local longest = 0
		for _, p in rolled do
			local r = if type(p) == "table" then PetsConfig.Rarities[p.Rarity] else nil
			longest = math.max(longest, if r then num(r.WakeSeconds, 9.15) else 9.15)
		end
		return longest + num(PetsConfig.Wake.PerExtraPet, 0.9) * (#rolled - 1)
	end
	local longest = 1.4
	for _, p in rolled do
		local r = if type(p) == "table" then PetsConfig.Rarities[p.Rarity] else nil
		longest = math.max(longest, if r then num(r.RevealSeconds, 2.4) else 2.4)
	end
	return longest + (if style == "Aerial" then 0 else num(PetsConfig.RevealPlunge, 0)) + INTERCEPT_SECONDS * math.max(0, #rolled - 1)
end
```

Nothing else changes on the server: `STREAM_SLACK = 1`, `REVEAL_TAIL = 4`, `MILESTONE_SECONDS = 2.5`, `INTERCEPT_SECONDS = 0.55`, `DIVE_SECONDS = 1.5`. The auto-return is still `STREAM_SLACK + revealSeconds + milestone + REVEAL_TAIL` after the landing (the `task.delay` near the end of `land`).
One Common pet: the server returns the player 14.15 s after landing; the client shows the summary at 9.15 s. Four Secret pets: 15.65 + 2.7 = 18.35, return at 23.35 s.
Plus the pre-stream call of H.1.

A landing with no pet (an unpaid run) keeps today's ending: 1.4 s of fall, the wings catch, the summary.

### I.2 Files

| File | Reused | Changed | Dropped for the Wake style |
|---|---|---|---|
| `src/client/CutsceneClient.luau` | token guard, `sleep`, `shot`, `uiCall`, `setHud`, `mark`, the pet sort, the summary / milestone / continue / `ReturnToHub` block (lines 1708-1875), `cleanup`, the QA seams | new `M.BeginFall(landingCF)`; `play` (line 764) branches to `playWake` when the style is Wake and there is a pet; `M.PlayReveal` (1878) hands its payload to a running Wake fall; `M.Abort` (1914) and `cleanup` (246) also clear the Wake state; move the summary block into a local `finish(...)` both styles call | `groundOpen` (924), `ladder` (1299), the catch and ride branches, `fallCF` (361), the `LADDER_*`, `CATCH_*` and `HERO_HOLD` constants |
| new `src/client/Pets/WakeReveal.luau` | the shape of `GroundReveal`: `New(env)` returns an object with `Fall(dt)`, `Step(dt)`, shots and beats | - | - |
| new `src/client/Pets/WakeSets.luau` | `LandingGround` for the isle | section H | - |
| `src/client/Pets/GroundReveal.luau` | - | none | not used by Wake; still the Ground style |
| `src/client/Pets/LandingGround.luau` | `Show`, `Hide`, the isle and its props | none | the landing ring part is hidden for Wake (set its transparency to 1) |
| `src/client/Pets/RevealStage.luau` | `Begin`, `Step`, `End`, `Hide` (wind streaks while falling), `ClearBox` (hides corridor decor in the fall column), `Dust`, `Tint`, and the tier pieces `GodRays`, `GoldRays`, `GoldPillar`, `RuneRing`, `Lanterns`, `Nova`, `StarBurst` | none | `Fit` (its spot lights come up seconds late at a far place), `BlowClouds`, the catch effects |
| `src/client/UI/RevealUI.luau` | the pet card (ribbon, name, tags, NEW!), `ShowSummary`, `ShowMilestone`, the SKIP pill, the bars, `Flash`, `Teaser`, `CardTop`, `SummaryLeft` | new `Veil`, `Lids`, `ShowOdds`, `HideOdds`, `SetSkipMode`; an income line on the card | the ladder gems |
| `src/client/PetVisualController.luau` | `SpawnAerialPet` (with `Hold`, `Walk`, `GroundY`, `MinSpan`), `MoveRevealPet`, `StepReveal`, `PlayRarityVFX`, `PlayRevealBurst`, `SetRevealSilhouette`, `PlayPetTrick` | new `SetRevealPose`, `SetRevealLook`, `RevealWalkTo` (F.6) | - |
| `src/client/FlightClient.luau` | `SetHold`, `GetHold`, `holdLanded` | `touchdown` (1095) calls `cs.BeginFall(landingCF)` when the style is Wake; the wait timer (1113-1119) and `onActiveState` (1326-1334) also act while the phase is "Revealing" and nothing was handed off, and call `cs.Abort()` | - |
| `src/client/CameraController.luau` | `SetCutsceneShot` with `Pos`, `Look`, `Fov`, `Roll`, `Rate`, `Snap`, `Track` | none | - |
| `src/client/Flight/WingMotion.luau` | - | modes "freefall" (two phases), "lie", "shake" (C.7) | - |

`BeginFall` does what the top of `play` does today: bump the token, `State.SetFlightState("Revealing")`, `setHud(false)`, bars on, duck the music. FlightClient's phase follows the state (line 1427), so `abortRun` already calls `cs.Abort()` on death (line 1158).

New `RevealUI` calls:

```lua
RevealUI.Veil(alpha: number, seconds: number, color: Color3?) -- full-screen cover on the RevealBars gui (edge to edge, lines 289-291); 1 = solid
RevealUI.Lids(open: number, seconds: number)                  -- two soft-edged black lids from the top and bottom; 0 = shut, 1 = off screen
RevealUI.ShowOdds(pet, seconds: number, instant: boolean?)    -- top-centre line: rarity ribbon and "1 in N"
RevealUI.HideOdds(seconds: number)
RevealUI.SetSkipMode(mode: string)                            -- "Wake": a tap anywhere or the SKIP pill fires SkipPressed; "Summary": today's rule; "Off"
```

- Lids: each is a black frame 1.6 screens wide and 0.62 high, with a `UICorner` of 0.5 on its inner side (a curved lid) and a `UIGradient` that fades the last 12 % (a soft edge). Top lid y = `-0.62 * open`; bottom lid y = `1 + 0.62 * open`.
- Odds line: at y 0.13. The ribbon shows the rarity name. Below it `"1 in " .. LuckMath.FormatOneIn(pet.OneIn)` in white with the black outline; Rare and up in the rarity colour. Prefix: `"GUARANTEED"` when `pet.Guaranteed`; the rarity name and "!" for Legendary and up ("LEGENDARY! 1 in 62"). It counts up with `UITheme.countTo` (line 697) over 0.8 s (Secret 1.6 s) while its transparency goes 1 to 0.
- Income line on the card: `"+" .. UITheme.fmtShort(LuckMath.PedestalIncome(pet, 0, 0)) .. "/s"` in Cash green. `LuckMath` is shared, so the client can compute it.

Client-local effects, parented to `workspace.CurrentCamera` (docs: effects on the Camera show only to that player): `BlurEffect` "WakeBlur" (`Size`), `ColorCorrectionEffect` "WakeTint" (`Brightness`, `Saturation`), `DepthOfFieldEffect` "WakeDoF" (`FocusDistance`, `InFocusRadius`, `NearIntensity`, `FarIntensity`). All three are removed in `cleanup` and `Abort`.

### I.3 Beats

`t` = seconds since the stall ended. Stamina 0 is `t = -0.45`. One Common pet.

| t | Beat | Screen | Character | Pets | Camera | Sound |
|---|---|---|---|---|---|---|
| -0.45 to 0 | Stall (`FlightClient.stepDive`, unchanged) | flight gauges fade | pitches back to 35 degrees; `flight` to `fallGasp`; wings flare | - | flight camera | wind loop stops |
| 0 to 0.35 | Drop | bars slide in; SKIP pill from 0.6 | `fallGasp`; starts to fall | - | A: side on, 16 studs away, a little above. It follows late, so the body drops through the frame. | `DiveWhoosh`; `FallWind` fades in to 0.5 over 0.4 s |
| 0.35 to 1.3 | Tumble | - | turns onto the back; flails; the wings beat twice and fail | - | B from 0.6: above and behind, looking down past the body at the cloud deck coming up | `WingFlap` at 0.5, 0.8, 1.1 (volume 0.2); wind pitch 0.9 rising |
| 1.3 to 2.4 | Long fall | - | `fallReach`; limbs and wings stream upward | - | C from 1.6: below and to one side, looking up at the body against the sky, falling with it. FOV 70 to 80. | wind full, pitch 1.25; `Heartbeat` at 2.0 and 2.5 (volume 0.3) |
| 2.4 to 3.0 | Into the clouds | from 2.75 a veil in the section's fog colour rises to 0.7 | `fallBrace` | - | D: pushes in to 4 studs from the head, from above and in front | wind peaks |
| 3.0 to 3.3 | Fade out | veil to solid black in 0.3 | - | - | - | wind down to 0.1 in 0.3 s; `BodyThud` at 3.25 (volume 0.5) |
| 3.3 to 3.9 | Black | black. Under it: move to the set, pose `lie`, spawn the pets, cut the camera | lying | already leaning in | first person, snapped | 0.15 s of silence; `Heartbeat` at 3.45; `BreathIn` at 3.6; the set's sound bed fades in; one quiet `PetGreet` at 3.8 |
| 3.9 to 5.9 | Eyes open | lids and blur by the table below. Odds line fades in 4.6 to 5.4. Pet name on the card at 5.4. | hidden (first person) | lean over; one tilts its head at 4.6; all perk at 5.0; the rarest hops at 5.5 | looking up, tilted 12 degrees toward the feet (so the head side is the top of the screen); sways 1.4 degrees; turns 8 degrees to the rarest at 5.2 | `WakeChime` at 3.9; `RevealPop` (or the tier's sting) at 5.0; `PetGreet` at 5.5 |
| 5.9 to 6.6 | Pull out | lids gone, blur 0, depth of field on | shown again; `headUp`, then `sitUp` | step back 1.2 studs, heads up | E at 5.9: straight up 3.2 studs over the face. F at 6.25: the wide shot, front and high. | - |
| 6.6 to 7.8 | Sit, look, kneel, stand | card stays | head shake, `lookBack`, `kneel`, `stand`; turns round to the pets | perk at 6.85; walk to the greeting arc 7.1 to 7.8 | F holds; from 7.1 it swings 55 degrees to the side into the two-shot G | `FootSoft` on pet steps; `WingFlap` at 7.6 (the wing shake) |
| 7.8 to 8.7 | Greet | size tag 7.9, NEW! 8.1, income 8.3 | `greetLow` or `greetHigh` | the rarest nuzzles the hand; others hop in turn, 0.25 s apart | G; slow push, FOV 45 to 42 | `PetGreet` at 7.9; a soft `RevealPop` at 8.1 |
| 8.7 | Set-piece (Uncommon and up) | - | stands, watches | the rarest is the hero | low push on the rarest pet | tier sound |
| 8.7 + extra | Summary | existing summary card (and the milestone card first, 2.5 s, on a first-time section) | idle | idle; they look at the player | the existing framing left of the card (`SummaryLeft`) | existing |
| on Continue | Home | veil to black 0.25 s; `HubAction("ReturnToHub")`; wait for `ActiveState == "Hub"` (up to `HUB_WAIT = 3`); `cleanup`; veil off in 0.35 s | at the hub | gone | default | sound bed out; music unducked |

Lids, blur and tint while the eyes open:

| t | Lids open | Blur size | Tint brightness |
|---|---|---|---|
| 3.9 | 0 | 24 | 0.15 |
| 4.3 | 0.35 | 20 | 0.12 |
| 4.55 | 0.10 | 22 | 0.12 |
| 5.0 | 0.70 | 10 | 0.06 |
| 5.15 | 0.45 | 10 | 0.06 |
| 5.6 | 1.0 | 2 | 0 |
| 5.9 | 1.0 | 0 | 0 |

Every step is eased (sine in-out). After the first opening the lids never shut fully. Two soft dips in two seconds is far from a strobe.

Fall path and cloud deck (in `WakeReveal`):

```lua
local function fallDrop(t: number): number -- studs fallen: speeds up toward 60 studs a second; 127.9 at 3 s
	return 60 * (t - 0.9 * (1 - math.exp(-t / 0.9)))
end
```

- Position: the stall point minus `fallDrop(t)` on Y. Rotation: `wakeFallRot` (G.4). Written with `fc.SetHold`.
- Decor in the way: `RevealStage.ClearBox(CFrame.new(stall - Vector3.new(0, 70, 0)), Vector3.new(44, 150, 44))` at `t = 0`.
- Cloud deck: 12 clones in a 3 x 4 grid, 45 to 70 studs wide, starting 140 studs under the stall point and rising 8 studs a second. The body meets it at 2.8 s. Per section, the same looks as the Day 3 cloud sea (`Corridor.luau:922-929`): 1 white `LayeredDeck`, 2 pink `FlatCumulus`, 3 storm-grey `LayeredDeck`, 4 blue see-through Neon `LayeredDeck`, 5 pale Neon `WispyRibbon`, 6 purple Neon `LayeredDeck`.
- Wind streaks: `RevealStage.Begin` and `RevealStage.Step(dt, centre, 85)` as `startFall` does today (`CutsceneClient.luau:525-700`).

### I.4 One to four pets (and five or six)

Pets are sorted rarest first for the Wake style. Decided by planner: the rarest pet owns the wake-up and its odds line. Reason: the owner asked for the rarity and number to fade in while waking; the big number belongs there.

Places round the head, at 3.3 s. Angle `a` is measured from the top of the screen toward screen right. Set space: `spot = head + Vector3.new(-math.sin(a), 0, -math.cos(a)) * R`.

| Pets | Angles (degrees), rarest first |
|---|---|
| 1 | 18 |
| 2 | 35, -35 |
| 3 | 0, 70, -70 |
| 4 | 26, -26, 78, -78 |
| 5 or 6 | the four above; the rest 3 studs further out at 0 and 52 (and -52), looking between the front row |

After the greet, each extra pet gets 0.9 s (`PerExtraPet`): the camera tracks to it, the card and the odds line switch to it (`ShowPet(pet, i, n)`, `ShowOdds(pet, 0.2, true)`), it hops and chirps, the character's head turns to it.
Order of the set-piece: the rarest pet's set-piece plays right after the greet, then the others' 0.9 s beats.

### I.5 By rarity

| Rarity | In the black | While the eyes open | Odds line | Set-piece after the greet | Sound at 5.0 |
|---|---|---|---|---|---|
| Common | - | - | white | a sparkle puff (`PlayRevealBurst`) | `RevealPop` |
| Uncommon | - | - | rarity colour | `PlayRarityVFX` | `RevealPop` |
| Rare | - | - | rarity colour | `PlayRarityVFX` and a `Dust` ring | `RevealPop` |
| Epic | - | - | rarity colour | the same, and the camera drops low | `RevealPop` at pitch 0.9 |
| Legendary | - | a gold glow behind the pet's blurred head: `RevealStage.GodRays(c, away, gold, 2)` | "LEGENDARY! 1 in N" in gold | `GoldRays` and `GoldPillar` at the pet | `RevealLegendary` |
| Mythic | the sky goes to dusk (the existing `lightFor` dark target through `LightingFx.TweenTo`) | the pets are rim-lit shapes in the dusk | "MYTHIC! 1 in N", a slow pulse | `RuneRing` under it, `Lanterns` round it, `Nova` in its colour | `RevealMythic` |
| Secret | black holds 0.8 s longer with `RevealUI.Teaser("The void trembles...")` | the pet is a black shape with a coloured rim (`SetRevealSilhouette`) until the lids are fully open; then `RevealUI.Flash(color, 0.3)` and the cover fades | "SECRET! 1 in N", counting for 1.6 s | `StarBurst`, `Nova`, `GodRays` | `RevealSecret` |

The set-piece lasts the rarity's extra seconds from I.1. The lighting change is undone with `LightingFx.Restore(snap, 0.6)` before the summary.

### I.6 Small and giant pets: framing

`len` = `PetsConfig.Footprint[id]` times the shown scale. `H` = the model's height.

| What | Formula |
|---|---|
| shown size | the real size (Giant 1.75, Colossal 2.5). `MinSpan = 3.6` in `SpawnAerialPet` so the smallest pets are not specks (it grows them by at most 1.5). |
| distance from the head | `R = 0.5 * len + 1.0` |
| lean | 28 degrees. If the pet's head would be under 1.6 studs high, use 15 degrees and `R = 0.5 * len + 0.6`. If over 7 studs, use 38 degrees and `headP = -0.7`. |
| flying pets | hover at `1.6 + 0.4 * H`, pitched 35 degrees down |
| first-person FOV | 70 for one or two pets, 78 for three or more, 84 if any `H` is over 9 |
| wide shot (F) | FOV 50. `tanV = math.tan(math.rad(25))`, `tanH = tanV * viewport.X / viewport.Y`. `W = 2 * max(R + 0.5 * len)` over the pets. `D = math.max(12, (0.5 * W + 2) / tanH, (0.55 * Hmax + 2) / tanV)`. Camera at `(0.45 * D, math.min(0.55 * D, 0.6 * Hmax + 4), 0.70 * D)` in set space, looking at `(0, 1.2, -1)`. |
| two-shot (G) | FOV 45. `D2 = math.max(9, 0.9 * D)`. Behind the character's right shoulder: `0.5 * D2` to the side, `0.75 * D2` back, `0.35 * D2 + 1.5` up. It looks at the midpoint of the character's head and the rarest pet's head. |
| greeting arc | each pet `2.6 + 0.5 * len` from the character, spread over 110 degrees in front of it |
| depth of field | wide shot: `FocusDistance = D`, `InFocusRadius = 0.5 * D`, `NearIntensity = 0.5`, `FarIntensity = 0.2`. Off in first person. |

A narrow phone (20:9) has a larger `tanH`, so `D` is set by height. A 4:3 tablet has a smaller `tanH`, so the camera backs off.
The card takes the bottom of the screen: keep the heads above `RevealUI.CardTop()` as the existing shots do.

### I.7 Skip

- During the stall, the fall, the fade and the black (`t < 3.9`): `RevealUI.SetSkipMode("Wake")`. A tap, a click, Space, or gamepad A anywhere, or the SKIP pill, fires `SkipPressed`. This works on every flight, new pets or not.
- On skip: veil to black in 0.12 s. Do the 3.3 s set-up at once. Wait for the payload. Then enter the eye table at its 5.0 row: lids 0.7 to 1 and blur 10 to 0 in 0.3 s; the odds line shown at once (no count); the name 0.2 s later. Go on from `t = 5.6`.
- After `t = 3.9`: `SetSkipMode("Off")`, unless every pet is already in the Index. Then today's rule applies (`allKnown`, `CutsceneClient.luau:823-837`): the SKIP pill shows and a press goes to the summary.
- `Settings.AutoSkip` keeps its meaning: the summary continues by itself (`autoContinue`, line 137).
- A skip only makes the client shorter. The server's timer is a cap.

### I.8 Reduced Motion

| Part | Calm version |
|---|---|
| fall | the body lies on its back and sways 5 degrees. No flail. One steady side camera, no shake, no FOV change. The cloud veil and the fade stay. |
| black | the same |
| eyes | one slow opening: lids 0 to 1 from 3.9 to 5.1, blur 16 to 0 by 5.4, no tint, no lid dips |
| first person | no sway |
| pull out | a 0.2 s dip to black replaces the swing from E to F |
| body | the same poses, plain easing, no head shake, no stroking |
| pets | they stand, turn their heads and wag. No hops, no running: they are placed at the greeting arc under the dip. |
| set-pieces | no `Flash`, no camera push, particles at half rate |
| odds line | fades in; no count-up |

### I.9 When things go wrong

| Case | What happens |
|---|---|
| the pet data is late | The fall needs no data. If it has not come by 3.3 s the screen stays black and `Heartbeat` repeats every 1.1 s. When it comes, the 3.3 s row runs. |
| the data never comes | 8 s after the stall (`REVEAL_WAIT`, `FlightClient.luau:61`) the existing timer fires `ReturnToHub` and `finishToHub`. Day 10 adds `cs.Abort()` there, so the veil and the wind go. The rewards were granted on the server at landing. |
| the data has no pet | `PlayReveal` stops the Wake fall where the body is and runs today's no-pet ending from there. |
| the player dies or respawns | `abortRun` calls `cs.Abort()` (line 1158). `Abort` now also: `RevealUI.Hide()` (which resets veil, lids, odds), removes the three camera effects, `WakeSets.Hide()`, clears the reveal pets, stops `FallWind` and the sound bed, restores the lighting snapshot, shows the character's parts again, sets `State.WakePose = nil`, turns the gameplay-paused notice back on. |
| the server returns the player early | `onActiveState` (line 1326) sees "Hub" and aborts the same way. |
| the player leaves | nothing to do on the client. The server already forfeits the run on leave. |
| an error in the cutscene code | the existing `pcall` round `play` (lines 1881-1908) fires `ReturnToHub` and runs `cleanup`. `BeginFall` gets the same wrapper. |
| the character is far away and the client stalls | `holdLanded` (line 1144) keeps writing the last hold CFrame, so the body never falls out of the world. The server's timer brings it home. |

What other players see: the lander stalls, falls for 3 seconds with a fall pose (G.5), then is gone to its set, 2,600 studs away. It comes back at the hub return point. Not done: a cloud puff where it vanished.

### I.10 Sound list

| Cue | Key | New? | Volume | Note |
|---|---|---|---|---|
| start of the fall | `DiveWhoosh` | no | 0.8 | as today |
| falling wind | `FallWind` (loop) | yes | 0.5, then 0.1 | pitch 0.9 to 1.25; stop at 3.9 |
| failing wing beats | `WingFlap` | yes (C.8) | 0.2 | three times |
| heart | `Heartbeat` | yes | 0.3 falling, 0.45 in the black | |
| soft landing | `BodyThud` | yes | 0.5 | in the black |
| breath | `BreathIn` | yes | 0.35 | |
| eyes open | `WakeChime` | yes | 0.4 | |
| pet voices | `PetGreet` | yes | 0.35 | pitch 0.8 to 1.5 by pet size (big is low) |
| pet steps | `FootSoft` | yes | 0.25 | on each planted foot of the near pets, at most 6 a second |
| name and tags | `RevealPop` | no | 0.8 / 0.4 | |
| tier stings | `RevealLegendary`, `RevealMythic`, `RevealSecret` | no | as today | |
| set sound bed | `AmbienceHub` or `WindLoop` (H.3) | no | 0.08 to 0.25 | |
| music | - | - | ducked 6 dB from the stall to the summary (`Signals.Duck`) | |

All new keys go through `tools/audio_search.py` (C.8) and `tools/check_sound_lengths.py`.

### I.11 Marks and checks

`mark(...)` names for the Wake style, with the planned time for one Common pet: `start` 0, `black` 3.3, `open` 3.9, `odds` 4.6, `wide` 5.9, `stand` 7.8, `pet1` 7.8, `holdEnd` 8.7, `summary` 8.7, `continue`.

| Check | Tool | Pass rule |
|---|---|---|
| timing per rarity and for 3 pets | `python tools/reveal_time.py d10` (add the new mark names; add a 4-pet case) | `errors 0`; each mark within 0.15 s of its planned time; `summary` no later than `WakeSeconds - 0.45 + 0.15` (plus 0.9 per extra pet) |
| clips to look at | `python tools/reveal_clip.py d10 common legendary secret multi` on `pc_16x9` and `phone_20x9`, with `size=Giant` and `size=Colossal`, and `zone=1` to `6` | clips and contact sheets saved; no script errors |
| odd endings | new `tools/wake_probe.py`, built on `ground_probe.py`: skip at 1 s; skip at 3.5 s; abort at 1.5 s; abort at 5 s; a second reveal replacing the first; Reduced Motion; payload held back 6 s (a Studio-only delay attribute `QA_RevealDelay` read where the Studio seam feeds the payload); payload never sent | after each: no `WakeSet`, `LandingGround` or reveal pet left in workspace; no `WakeBlur`, `WakeTint`, `WakeDoF` in the camera; veil and lids off; `PlatformStand` false; the character within 40 studs of the hub floor; `State.WakePose` nil |
| old style still works | set `QA_RevealStyle = "Ground"` (a Studio-only override read beside `QA_RevealPlunge`, line 847) and run `python tools/ground_probe.py` | PASS as on Day 9 |
| whole flight | `python tools/ship.py --flight --soak --leak` | no errors; the leak probe's flight mode shows no growth beyond the expected pet and Index entries |
| server budget | the soak report | no player is returned before its summary showed; `RevealSeconds` log line matches I.1 |
| no pause | `Player.GameplayPaused` sampled during `flight_full.py` | false throughout |
| photosensitivity | from the `reveal_clip.py` frames: mean frame brightness per 0.1 s | no more than 2 swings of over 20 % of full range within any 1 s |

Owner judges by eye: every clip. The fall (does it feel like falling, not hanging). The black (too long?). The eyes (soft enough). Pets leaning in (close and big enough). The stand-up. Each rarity's moment. Phone framing.

Risks and fallbacks:
- The first-person view makes some players queasy. Fallback: one config value `PetsConfig.Wake.FirstPerson = false` starts the wake-up at shot E (over the face) with the same lids and blur.
- The 9 seconds feel long on the 30th flight. The skip covers it. If the owner wants it shorter still: `Wake.Fall = 2.2` and `Wake.Rise = 1.5` are safe to lower; update `WakeSeconds` by the same amounts.
- Pets clip into the camera in first person. Fallback: raise the camera's near distance by moving the camera 0.4 studs toward the feet, and cap the lean at 22 degrees.

---

## J. Order of work

Each step ends with the game working and a commit (as kg-sato, no AI trailer; ask before any push). Run the step's checks before the next step. `python tools/ship.py` with no flags (sync, gate0, compile, smoke) runs after every step and is not repeated in the tables.

The reveal stays on the Day 9 style (`PetsConfig.RevealStyle = "Ground"`) until step 10e. Steps 3 to 9 build the pieces without changing what a player sees at landing.

### J.1 Steps

**Step 0. Baseline. No code.**
- Run: `python tools/ship.py --sweep --hud --reveal --petcost --flight`, `python tools/hub_cost.py 30`.
- Read once, in Edit: `workspace.StreamingIntegrityMode`, `StreamingMinRadius`, `StreamingTargetRadius` (a three-line file under `tools/gates/`, run with `python tools/studio.py luau <file>`).
- Write the numbers down in the build log: flight triangles (mean, peak), draw calls, 80-pet draw calls and triangles, client ms a frame, world parts.
- These are the "before" for every pass rule that says "at most the Day 9 value".

**Step 1. Bright UI (section A).**
- Files: `src/shared/UI/UITheme.luau`, `src/client/UI/ScreenManager.luau`, `ScreenKit.luau`, `Sidebar.luau`, `src/client/HUDController.luau` (the `SCREENS` list), the screens in A.5, `RevealUI.luau` (colours only), `tools/gates/ui_probe.luau`.
- Checks: A.7.
- Risk: a screen's own layout fights the new header on small phones. Fallback in A.7.
- Owner's eye: the sweep sheets beside `grid.jpg`.

**Step 2. Stamina bar (section B).**
- Files: `src/client/DynamicHUDController.luau`; new `tools/stamina_probe.py`.
- Checks: B.6, and `python tools/ship.py --hud --flight`.
- Risk and fallback: B.6.
- Owner's eye: one flight on PC, one on a phone shape.

**Step 3. Shared poses and tilt (G.2, section D).**
- Files: new `src/client/Flight/BodyPose.luau`; `src/client/FlightClient.luau`; `src/client/CutsceneClient.luau` (uses the module; same motion as before); new `tools/tilt_probe.py`, `tools/pose_probe.py`.
- Checks: D.4, the `pose_probe` row of G.7, `python tools/ship.py --flight --reveal`, `python tools/ground_probe.py`.
- Risk: the move of the pose code changes the Day 9 reveal. Fallback: `ground_probe.py` and one `reveal_clip.py d10pre common` clip compared with the Day 9 clip before going on.
- Owner's eye: the tilt in one flight.

**Step 4. Wing beat and body bob (C.1 to C.7, G.3).**
- Files: `src/client/Flight/WingMotion.luau`, `src/client/FlightClient.luau` (the added pose terms); new `tools/wingbeat_probe.py`.
- Checks: the motion rows of C.9.
- Risk: the twist sign is wrong (C.4). One look at `wing_check.py --fly`.
- Owner's eye: all six tiers flying.

**Step 5. Sounds (C.8 and the keys of I.10).**
- Files: `tools/audio_search.py` (`WANT`), then run it; `assets/audio/PICKS.md`; `src/shared/AudioConfig.luau`; `src/client/AudioController.luau` (`PlayAt`); `WingMotion.luau` (the triggers).
- Checks: the sound rows of C.9.
- Risk: nothing usable from an allowed creator. Fallback table in C.8.
- Owner's ear: ten flights' worth of flapping.

**Step 6. Limbs, pilot (section F).**
- Files: `tools/art/sculpt.py`, `petkit.py`, `sculpt_pets.py`, `pet_tune.py`; new `tools/art/limb_contract.py`; `tools/art/pets5/s1.py` (SkyChick) and `s1b.py` (WindBunny, CloudPuppy); `src/client/PetVisualController.luau` (limb list, gaits, solver; the old `Legs` path stays); `src/client/Pets/PetStyles.luau` (`RoleOf`); new `tools/pet_gait_probe.py`.
- Three pilot pets cover the three kinds: 4 legs x 2 parts, 2 legs, 4 legs x 1 part.
- Checks: F.8 for the three; `python tools/pet_tricks_probe.py` for all 24.
- Risk: holes at the hips; triangle caps. Fallbacks in F.8. Settle both here, before the other 17.
- Owner's eye: the three gait sheets.

**Step 7. Limbs, the other 17 pets with legs.** Four batches, one build, install and probe per batch:
1. `s2.py`: PrismFox, SkyUnicorn, RainbowPegasus.
2. `s3.py`: SparkWolf, ThunderOwl, LightningGriffin, StormDragon.
3. `s1b.py` GoldenRobin; `s4a.py` StarHamster; `s4b.py` MechaDog, AstroCat.
4. `s5.py` MoonRabbit, CraterGolem, LunarWolf; `s6.py` CosmicLion; `s6b.py` StarlightPhoenix, NebulaDragon.
- Then: `python tools/pets_perf.py 80`, `python tools/pets_probe.py`, the full `pet_gait_probe.py`. Remove the old `Legs` / `Feet` path and table entries.
- Checks: F.8, all rows.
- The Blender work needs no Studio. It can run beside steps 1 to 5.
- Owner's eye: all gait sheets.

**Step 8. Pens (section E).**
- Files: `src/shared/Config/WorldConfig.luau`, `src/server/WorldBuilder/Plots.luau`, `tools/art/hub_decor.py`, then `hub_props_swap.py` and `build_world.py Plots`; `src/client/PetVisualController.luau` (`refreshPedestal`, `stepPens`), `src/client/UI/WorldBillboards.luau`, the text rows of E.7, `src/client/TutorialClient.luau`, `tools/gates/gate0.luau`, the tools of E.9; new `tools/pen_probe.py`.
- Checks: E.9.
- Risk: cost on phones with 8 full plots. Fallback in E.5.
- Owner's eye: a full pen, a pen with a Colossal pet, a locked space being bought.

**Step 9. Wake-up sets (section H).**
- Files: `WorldConfig.luau` (`WakeSpot`), new `src/client/Pets/WakeSets.luau`, the `QAWakeSet` seam; new `tools/wake_sets_probe.py`.
- Checks: H.5.
- Risk: a streaming pause at the far spot. Fallback in H.5.
- Owner's eye: the 36 captures.

**Step 10. The cutscene (section I).** Developed behind the Studio override `QA_RevealStyle = "Wake"`.
- 10a. `PetsConfig` keys, `FlightServer.revealSeconds` and the pre-stream call, `RevealUI.Veil` and `SetSkipMode`, new `src/client/Pets/WakeReveal.luau` with the fall, the cloud deck, the fade, the black, the move to the set and the way home; `CutsceneClient.BeginFall` and `finish`; `FlightClient.touchdown` and its timers. Pets simply stand at the greeting arc. Check: `flight_full.py`, new `tools/wake_probe.py` (abort and no-payload cases).
- 10b. `RevealUI.Lids`, `ShowOdds`; the camera effects; first person; pets lean in (`SetRevealPose`, `SetRevealLook`). Check: `reveal_clip.py` common and multi.
- 10c. The pull-out, the body poses of G.4, `RevealWalkTo`, the greeting, the card tags and the income line. Check: `reveal_time.py`, clips.
- 10d. Rarity set-pieces, the extra-pet beats, the skip, Reduced Motion, every row of I.9. Check: the whole of I.11.
- 10e. Set `PetsConfig.RevealStyle = "Wake"`. Run `python tools/ship.py --reveal --flight --soak --leak`.
- Risk: the biggest step. If it runs out of time, the game still ships on "Ground" with everything from steps 1 to 9.
- Owner's eye: every clip (I.11).

**Step 11. Other players (G.5), then the hub extras (G.6) if there is time.**
- Files: new `src/client/Flight/BodyMotion.luau`; `FlightClient.luau` (start it).
- Checks: the last row of G.7.

**Step 12. Close.**
- `python tools/ship.py --sweep --hud --reveal --petcost --flight --soak --leak`, `python tools/pen_probe.py` then `python tools/hub_cost.py 30`, the z-fight scan, `python tools/check_sound_lengths.py`.
- Compare with step 0: flight triangles at most the Day 9 mean and peak (the flight drew nothing new); world parts at most 2,500.
- Update `docs/CONTRACTS.md` with the names in J.4 and write `docs/DAY10_BUILD_LOG.md` with PASS, FAIL and UNVERIFIED lines as on Day 9.
- `python tools/ship.py --save` when nothing failed.

### J.2 What depends on what

| Step | Needs |
|---|---|
| 4 | 3 (`State.Tilt`, `BodyPose`) |
| 5 | 4 (the beat's phase wrap) |
| 7 | 6 |
| 8 | 6 for walking legs. It can ship on the old gait if 7 is late. |
| 10 | 3, 4, 6 and 7 (pet poses), 9 |
| 11 | 3, 4 |

Steps 1 and 2 are free of the others. The Blender side of 6 and 7 is free of Studio.

### J.3 Cut line

All of A to I is wanted. If time runs short, drop from the bottom of this list first:

1. Hub extras: look at pets, greet your follower (G.6).
2. The second row for a 5th and 6th pet. Fallback: they stand behind and get their 0.9 s beat only.
3. The "both" pen mode. Fallback: those four pets are "air" only.
4. Separate jet and crystal sounds. Fallback: `WingFlap` at pitch 0.7 and 1.6.
5. Depth of field in the wide shot.
6. Other players' body poses (G.5).
7. Two-part legs for the heaviest four pets (LunarWolf, CosmicLion, StormDragon, NebulaDragon). Fallback: one part per leg.

### J.4 New names (for `docs/CONTRACTS.md`)

| Kind | Names |
|---|---|
| client state | `State.Tilt = { Roll, Yaw, Pitch }`, `State.Beat = { f, w, amp }`, `State.WakePose` |
| modules | `client/Flight/BodyPose`, `client/Flight/BodyMotion`, `client/Pets/WakeSets`, `client/Pets/WakeReveal` |
| functions | `WingMotion.BeatOf(player)`, `AudioController.PlayAt(key, part, opts)`, `CutsceneClient.BeginFall(landingCF)`, `PetVisualController.SetRevealPose / SetRevealLook / RevealWalkTo`, `RevealUI.Veil / Lids / ShowOdds / HideOdds / SetSkipMode`, `UITheme.candyButton { Tile = true }`, `Kit.card { Tone = ... }` |
| config | `PetsConfig.RevealStyle`, `PetsConfig.Wake`, `Rarities[*].WakeSeconds`, `WorldConfig.Pen`, `WorldConfig.WakeSpot(plotIndex)` |
| audio keys | `WingFlap`, `WingFlapBig`, `WingJet`, `WingCrystal`, `FallWind`, `Heartbeat`, `BreathIn`, `BodyThud`, `WakeChime`, `PetGreet`, `FootSoft` |
| props | `Props.PenNest`; `Props.PlotFence` (now with a front and a gate) |
| pet parts | `LegFL`, `LegFR`, `LegHL`, `LegHR`, `ShinFL`, `ShinFR`, `ShinHL`, `ShinHR`, `LegL`, `LegR`; motions `"leg"`, `"shin"` |
| Studio-only seams | `QASteerX`, `QASteerY`, `QAWakeSet`, `QA_RevealStyle`, `QA_RevealDelay`, `PetVisualController.QAGait` |
| new tools | `tools/stamina_probe.py`, `tilt_probe.py`, `pose_probe.py`, `wingbeat_probe.py`, `pet_gait_probe.py`, `pen_probe.py`, `wake_sets_probe.py`, `wake_probe.py`, `tools/art/limb_contract.py` |
| unchanged on purpose | every name in E.8 |

### J.5 What the owner must judge by eye (and ear)

1. The bright UI on every screen, on PC and phone, next to the reference.
2. The six side tiles.
3. The stamina bar's place and size in flight.
4. Each wing tier's flap, and the flap sounds over a long session.
5. The tilt: slight and springy, not seasick.
6. A full pen: crowding, big pets, labels, the gate.
7. Every pet's gait sheet and a walk past a real pen.
8. The character's fall, wake-up and stand.
9. The six sets, three views each.
10. The cutscene for each rarity, for 1 to 4 pets, for Giant and Colossal, on PC and phone. With Reduced Motion on.
11. The first-person moment: comfortable or not.

### J.6 Not verified by the planner

| Item | Why it matters | How the builder settles it |
|---|---|---|
| the place's streaming settings | a pause when the character jumps to the far set | step 0 reads them; H.5 has the fallback |
| sign of the wing twist | leading edge up or down | `wing_check.py --fly`, step 4 |
| sign of `Root` x = 90 | on the back or on the face | `pose_probe.py`, step 3 |
| `BulkMoveTo` with welded parts | only for the pen cost fallback | a five-line test on one pet |
| triangles after the leg split | caps | `pet_tune.py` and `limb_contract.py`, step 6 |
| holes at hips at full swing | looks | gait sheets, step 6 |
| the front axis of the six wall meshes | which way to turn them in the sets | copy the turn from `Corridor.luau:961-1010` |
| the look of the eyelid edge (corner plus gradient) | soft or hard | one capture in 10b |
| depth of field at low graphics levels | it may not draw; harmless | look once at quality 1 |
| allowed-creator sounds for the 11 new keys | licence | `audio_search.py`, step 5; fallbacks in C.8 |
| a real phone: frame rate, memory, touch | everything | not possible in Studio; say so in the build log |
| the corridor props inside a fall column in each section | the body passing through an island | `RevealStage.ClearBox`; clips with `at=` in `reveal_clip.py` for two stall points per section |
| cost numbers in E.5 and F.7 | they are estimates from Day 6 figures | `hub_cost.py` and `pets_perf.py` |

The planner ran no Studio tool, no build and no upload. Every number that is not a measurement from the repo or the reference image is a design value to tune by eye.
