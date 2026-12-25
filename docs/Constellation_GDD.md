# Constellation — V1 Game Spec (Numbers & Rules Locked)

| Field | Locked Value |
| :--- | :--- |
| **Title** | Constellation |
| **Theme** | Sky & Space Niches -> Constellations (Mount Olympus reserved for Sections 11–12) |
| **Art Split** | Classic Roblox Studs on Map, Ground & Plots + Smooth Low-Poly Pets, Wings & Props |
| **Server Layout** | `8` Players Max — Shared Central Hub + `8` Assigned Edge Base Plots |
| **V1 Scope** | Hub + Sections `1–6` (`0–2,700` Studs) \| `24` Base Pets \| `6` Buyable Wing Tiers |
| **Last Updated** | 2026-12-06 |

---

## 1. Core Gameplay Loop (5 Concrete Steps)

1. **Set Power (`10%–100%`):** Adjust bottom-left Power Slider on Launch Pad. HUD highlights projected ground landing section.
2. **Launch Timing (`1.0s`):** Click Launch to stop moving bar: **Green = `1.15x` Reach**, **Yellow = `1.00x` Reach**, **Red = `0.80x` Reach**.
3. **Diagonal Corridor Flight (`5–10s`):** Character travels up `20°` diagonal tunnel (`0–2,700` studs). Steer `(ox, oy)` through **Star Rings** (`+Stamina`), **Section Pickups** (`+Stardust`, `+Run Luck %`), and around static **Storm Clouds** (`-15%` Stamina; invulnerable + shatter VFX in cleared earlier sections).
4. **Fall Cutscene & Pet Reveal:** At `0` stamina, character dives `1.5s` onto the Ground Biome slab directly below -> shockwave attracts `1..4` pets -> RNG Reveal plays:
   - `Common–Epic`: `0.8s` reveal pop-up.
   - `Legendary`: `3.0s` gold light beam cutscene.
   - `Mythic`: `5.0s` dark-sky pulsing rune + `360°` orbit cutscene.
   - `Secret`: `7.5s` blackout star-crack + server banner cutscene.
   - *Skip Rule:* `SKIP` enabled only if pet is already unlocked in `PetIndex`.
5. **Hub Progression:** Place pets on Base Plot Pedestals (`Stardust/sec` + `Training Mult`), equip `1` pet in Role-Locked Active Slot (`4` stats max), buy deterministic Wing Tiers (`1–6`), use Training Shrine (`1x` AFK / `4x` Overdrive), and claim `1h/6h/24h` Island Chests.

---

## 2. Hard V1 Economy, Rarity, Size & Cap Numbers

### Base Pet Rarity Table (`~2x` Stricter Global Odds — Additive Luck)

| Rarity | Base Roll Chance | Base `Stardust/sec` Mult | Reveal Cutscene |
| :--- | :--- | :--- | :--- |
| **Common** | `55.00%` | `1.0x` | `0.8s` Pop-up |
| **Uncommon** | `26.00%` | `2.2x` | `0.8s` Pop-up |
| **Rare** | `12.00%` | `5.0x` | `0.8s` Pop-up |
| **Epic** | `5.00%` | `14.0x` | `0.8s` Pop-up |
| **Legendary** | `1.60%` | `40.0x` | `3.0s` Gold Beam |
| **Mythic** | `0.35%` | `125.0x` | `5.0s` Dark Orbit |
| **Secret** | `0.05%` (`1 in 2,000`) | `400.0x` | `7.5s` Blackout + Server Banner |

### Physical Pet Size Table (`petModel:ScaleTo()`)

| Size Tier | Roll Chance | Visual Scale | Income Multiplier |
| :--- | :--- | :--- | :--- |
| **Normal** | `88.0%` | `1.00x` | `1.0x` |
| **Giant** | `10.5%` | `1.75x` | `2.5x` |
| **Colossal** | `1.5%` | `2.50x` | `6.0x` |

### Event Modifiers & System Caps

| System | Locked V1 Rule / Number |
| :--- | :--- |
| **Sky Event Modifiers** | `20%` modifier roll rate during active 15–30m Event: **Solar `3x`**, **Storm `5x`**, **Eclipse `8x`** |
| **Base Plot Pedestals** | Start `4` slots -> Max `10` slots (`+1` Sec 2, `+1` Sec 4, `+1` Sec 6, `+1` First Index Clear, `+2` Stardust/VIP) |
| **Pet Inventory Bag** | `50` slots start -> `100` via Stardust upgrade -> `+100` via Game Pass (`Auto-Delete` unlocks at Sec 3) |
| **Active Equip Slot** | `1` Role-Locked Slot (`4` max stats: `Stardust %`, `Wing Power %`, `Stamina/Speed`, `Luck`) |
| **Overdrive Bar** | Tutorial awards **`60%`** (`~3.5–4.0m` to first `READY`). Ongoing: `~7–10m` active / `~25–30m` AFK. Active: `120s` of **`4x` Wing Power (Flying + Training) + `+100%` Additive Luck** (pauses during cutscenes only) |
| **Daily Streak & Index** | 7-Day Streak (`36–48h` grace; Luck starts on `CLAIM`; Day 7 pet/wing). Pet Index: `+1.5%` Stardust/pet + Section Clear unlock (`+1` Pedestal or `+10%` Speed) |

---

## 3. V1 Monetization Table (Default Prices)

| Category | Item Name | Price | Effect |
| :--- | :--- | :--- | :--- |
| **Game Pass** | `+2 Pet Drops (3x Multi-Pet)` | `399 R$` | Rolls 3 pets per landing (4 total after Sec 5) |
| **Game Pass** | `VIP` | `299 R$` | `+25%` Additive Luck, `+1` Pedestal, Gold Chat Tag |
| **Game Pass** | `2x Stardust` | `249 R$` | Doubles all Stardust gains |
| **Game Pass** | `2x Wing Power` | `199 R$` | Doubles Wing Power from flying & training |
| **Game Pass** | `Auto-Launch` | `149 R$` | Launches, steers, picks the rarest pet and starts again |
| **Dev Product** | `Instant 100% Overdrive` | `29 R$` | Sets Overdrive Bar to `100% READY` immediately |
| **Dev Product** | `15-Min +100% Luck Potion` | `49 R$` | `+100%` Additive Luck for 15 minutes |
| **Dev Product** | `Starter Bundle` | `79 R$` | Wing Tier 2 + Rare Pet + 15m Luck Potion |
| **Dev Product** | `Server Sky Event (15m)` | `99 R$` | Triggers random Major Sky Event for entire server |

---

## 4. Sections 1–6 V1 Launch (`0–2,700` Studs) & Sections 7–12 Roadmap

| # | Section | Corridor (`s`) | Speed | Flight Time | Obstacles | First-Time Breakthrough Reward (`BadgeService`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Breeze Valley** | `0 – 300` | `60 s/s` | `~5.0s` | None | Starter Section (`60%` Tutorial Overdrive) |
| **2** | **Rainbow Cloudlands** | `300 – 650` | `100 s/s` | `~6.5s` | Static Storm Clouds (`-15%` stamina) | `+1` Pedestal Slot + `+25%` Overdrive |
| **3** | **Thunder Spire** | `650 – 1,050` | `140 s/s` | `~7.5s` | Static Storm Clouds | Guaranteed Rare+ Storm Pet + Auto-Delete |
| **4** | **Starlight Orbit** | `1,050 – 1,550` | `180 s/s` | `~8.6s` | Static Storm Clouds | `+1` Pedestal Slot + `+10%` Wing Speed |
| **5** | **Lunar Crater** | `1,550 – 2,100` | `220 s/s` | `~9.5s` | Static Storm Clouds + wider ring gaps | Free `+1 Pet Per Drop` (`2` Pets/Drop) |
| **6** | **Zodiac Nebula** | `2,100 – 2,700` | `250 s/s` | `~10.0s` | Cosmic Storm Clouds (shattered if maxed) | `+1` Pedestal Slot + `+25%` Luck + Pioneer Trail |
| **7–10** | *Mars Core, Saturn Rings, Cyber Mothership, Event Horizon* | *Update 1–2* | *TBD* | *TBD* | *TBD* | *Post-Launch Expansion* |
| **11–12** | *Mount Olympus, Celestial Pantheon* | *Update 2 Endgame* | *TBD* | *TBD* | *TBD* | *Post-Launch Late-Game Climax* |

---

## 5. V1 Scope Boundary (Build vs. Defer)

| V1 Launch MVP (Build Now) | Deferred to Update 1+ (Do NOT Build Yet) |
| :--- | :--- |
| Shared Central Hub + `8` Assigned Stud Plots + `6` Biome Ground Slabs | Sections `7–12` (Mars, Saturn, Cyber, Black Hole, Olympus, Pantheon) |
| Power Slider (`10–100%`) + `1s` Timing Bar + `2,700`-stud Sky Corridor | Enchanting Reroll Machines |
| Multi-Pet Drops (`1->4`), Size Scaling (`1x/1.75x/2.5x`), `3s/5s/7.5s` Cutscenes | Flying Tournaments / PvP Races |
| Deterministic Wing Shop (`Tiers 1–6`), Hub Training Pad, `1h/6h/24h` Chests | 5-Min Merchant Restock Shop & 3-to-1 Fusion Forge |
| Overdrive (`60%` tutorial -> `4x` Power + `+100%` Luck), 3m Surge, 15–30m Events | Shared-Server Stealing, Trading Plaza, Clans, Battle Passes |

---

## 6. Vault-Hardened Retention, Juice, Audio & Compliance Spec (Locked Additions)

### 6A. Progressive FTUE (`0–180s`) & Creator Rewards `10-Minute` Curve
- **0–15s (Frame, Don't Explain):** Spawn at `(0, 2, +20)` looking straight down the `-Z` runway at the Launch Pad (`(0, 2, -75)`) with Wing Tier 1 equipped (`80–90%` viewport open). Hide secondary menus (Pet Index, Auto-Delete, Daily Streak, Shop chrome) until after the first upgrade win.
- **15–60s (Safe Core-Verb Sandbox):** First launch through threat-free Breeze Valley (`0–300` studs) with easy Star Rings -> lands on first pet + automatically guides player to place it on Pedestal 1.
- **60–120s (First Upgrade Win + HUD Reveal):** Trigger directional light cone toward Pedestal/Wing upgrade once affordable, fire `AnalyticsService` `FirstUpgrade` funnel step, then reveal secondary HUD clusters cleanly.
- **120–180s (Safe Threat Tease + 90s Grace):** Grant a `90s` early hazard grace window on first join; surface Storm Clouds visually/audibly before stamina penalty activates.
- **Creator Rewards `10-Minute` Curve:** Schedule first guaranteed feel-good Surge/Event boost around **minute 7–8 (`480s`)** and a second peak around **minute 11 (`660s`)** so organic sessions cross Roblox's `10-minute` Creator Rewards threshold cleanly. Fire a server-fed **"Closest Upgrade"** toast whenever player reaches `80–85%` (`15–20%` remaining) of next Wing Tier or Pedestal slot. Plan `2–5` active A/B thumbnails (`F_UI_Icons_Thumbs\REF-194..197.png`) for Thumbnail Personalization.

### 6B. `1.0s` Launch Timing Bar & Corridor Steering Feel
- **Pre-Hit Audio Telegraph + Signed Feedback:** Rising-pitch approach ticks + sweet-spot heat glint before stop. Show explicit **`TOO EARLY`** / **`TOO LATE`** directional text from signed bar offset on Good/Miss stops, vs ascending chime + `"FLAWLESS?"` streak prompt on consecutive Perfects.
- **Impact Micro-Juice:** On launch release: `50–70 ms` hit-stop (`ParticleEmitter.TimeScale = 0`, never freeze UI or audio), camera FOV punch `70° -> 66°` (`40 ms`) -> `SmoothDamp` climb to `80°` during high-speed flight, local pet/pad `Highlight` flash (`120 ms`, destroyed immediately), and `+6%` ascending pitch climb per consecutive Perfect streak.
- **Corridor Clarity & Comfort:** Sight telegraph `>= 0.9s` (`Atmosphere` haze/fog draw distance strictly exceeds `speed * 0.9s`, i.e., `> 225` studs at `250 s/s` max speed). Wave-paced sky chunks (`0–15%` calm -> build -> Star Ring breather -> climax -> landing dive). Cap curve roll at `<= 3°`, zero head-bob, and honor `ReducedMotion` (disables shake/roll/FOV shifts).

### 6C. Ethical Retention, Zero-Voice Co-Op & Dynamic HUD
- **Non-Expiring Pity & Transparency:** Persist `PityCounter` and last-`50` `RollHistory` in `ProfileStore` (never reset on rejoin). Support **Skip** (unlocked pets) and **Replay Cutscene** inside Pet Index. Award a positively framed **Rested Bonus** banking offline cooldown credit up to `24h`.
- **Zero-Voice Hub Co-Op:** Bind `[G]` (plus touch/wheel button) for a **Sky Salute / Wing Clink**: responding within `2.5s` gives both players a mutual `15s` `+10%` speed/luck spark (`20s` cooldown). Add lightweight server-mate Trophy/Rare-Drop broadcasts (`REF-163`).
- **HUD Discipline & `Dynamic HUD` Mode:** Max `2–3` tight corner clusters (`<= 5` persistent elements, zero pulsing red dots—use calm static dots). Include `HUD Mode: Standard / Dynamic` in Settings (`Dynamic` fades calm chrome to `GroupTransparency 0.75`, snapping to `0` on currency gain or hazard). Pair every rarity/status color with a distinct icon/glyph.

### 6D. Oct 2026 Roblox Monetization & Paid Random Items Compliance
Because `VIP (+25% Luck)`, `15-Min +100% Luck Potion`, and `Server Sky Event` modify random pet roll probabilities, Constellation applies full Paid Random Items compliance across **every** roll surface:
1. **Worded `"Odds"` / `"Rates"` Buttons:** Every launch/shop/potion/index surface exposing random rolls or luck boosts must show a clearly labeled **`"Odds"` / `"Rates"`** text button before purchase (never a bare `(i)` icon), plus a live numeric before -> after delta on luck boosts (`Disabled` when player is at luck cap).
2. **Single-Source Flattened Odds (`LuckMath.FlattenOdds`):** Server RNG and client Odds modal read the exact same table (`sum = 100%`), rounded to `>= 4` decimal places past the first non-zero digit with the rounding disclaimer.
3. **`PolicyService` Fail-Closed Gating:** Server queries `GetPolicyInfoForPlayerAsync` (`3x` retry, fail-closed `RandomItemsRestricted = true` on error) and blocks paid luck/random triggers server-side for restricted players while offering earnable free progression.
4. **Dynamic Pricing & Server Boost Copy:** Fetch every on-screen Robux price live via `MarketplaceService:GetProductInfoAsync` (never hard-coded in UI). Server-wide `99 R$` boost must clearly state *"this server"* and stack duration cleanly.

### 6E. Audio Craft Rules (`AudioClient.luau`)
- **Two-Element Hit Rule:** Pair every Star Ring, pickup, and impact with 1 low body thump + 1 bright celestial chime. Vary repeat SFX with `0.93–1.09` `PlaybackSpeed` jitter and `+0.05–0.06` pentatonic pitch climbs on streaks.
- **Mix Breathing & Mobile Perf:** The music never rests and is never ducked (owner, 2026-12-22: "the music dims at certain points"; this replaces the `18–35s` gaps and the `-6 dB` ducking); force `SoundService.AcousticSimulationEnabled = false` on mobile/low quality.
