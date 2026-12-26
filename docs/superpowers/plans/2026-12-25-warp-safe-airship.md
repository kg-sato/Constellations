# Warp launch, safe landing, pet airship (owner, 2026-12-25: "Build all three")

> The airship was remade on 2026-12-26 (trips, three upgrades, better crates, treasures): its rules here are the first version's, the live ones are in `AirshipConfig` and `docs/CONTRACTS.md`.

What the owner said yes to:
1. **Warp launch**: you start just before the furthest section your wings can reach. A 2 to 3 second warp shows the old sections rushing past and you still get their money. Every flight takes about 12 to 15 seconds. You can pick an older section to hunt for missing pets.
2. **Safe landing**: wings and training alone decide how far you get. A cloud never costs distance. Rings, pickups and a perfect launch add luck and money. If you let go of the controls, the wings fly a safe line by themselves. A bad run still gets a pet.
3. **Pet airship** (from section 10, about 3x money): spare pets from the bag are the crew. The ship sails off while you play and comes back with crates you open yourself. You can upgrade it, and it keeps sailing while you are offline.

## Rules: warp (LuckMath.WarpStart, server decides)
- z = the section the flight will reach, but never past the first one he has not seen (SeenZone + 1), so a new section is always flown into and keeps its film.
- StartS = the smaller of (gate of z minus 1.5 s of speed) and (baseMaxS minus 12 s of speed). If that saves under 4 s, there is no warp (StartS 0).
- The power slider of the launch screen already picks an older section; the warp follows it.
- Skipped sections: the landing pays for the whole distance as before; their rings are paid as a flat sum (LuckMath.WarpPay), shown during the warp.
- Client: he flies 0 to StartS in 2.2 s (no pickups, no clouds, no steering), sections flash past, then the normal flight. Reduced Motion: no speed lines, no lens punch.

## Rules: safe landing
- LuckMath.TIMING_BONUS (Perfect 0.15, Good 0.05, Miss 0) is added to the landing's luck and money like the ring streak. Timing, rings and clouds never change distance: HardMaxS = BaseMaxS.
- A cloud still tumbles him (fun), and costs nothing.
- Hands off the stick for 0.6 s: FlightAim.Safe steers round storm clouds and back to the middle. It never goes for rings (the Auto-Launch pass does).
- WingsConfig.StaminaSeconds rise by what rings and timing gave the average player, so sections open when they did.

## Rules: airship (config src/shared/Config/AirshipConfig.luau, server src/server/Systems/AirshipServer.luau)
- Unlocked when BestZone >= 10. Save field Airship = { Level = 1, Crew = { uid }, Since = unix, Crates = 0 }.
- Crew: pets that are not in the pen; a crew pet cannot be sold, merged or placed until it is taken off. Rarer pets carry more (Carry).
- With at least one pet aboard, a trip lasts TripSeconds and brings one crate, again and again, online and offline, until the hold (Levels[].Hold) is full.
- Crate: money = TripSeconds x pen income x Share x sum(Carry) / Slots, plus a chance of an extra (luck minutes, Wing Power, a pet). The server rolls it when it is opened. Never sold for Robux.
- Actions (HubAction): AirshipCrew { Crew = { uid } }, AirshipOpen {}, AirshipUpgrade {}. Snapshot key Airship = { Level, Crew, Crates, NextAt = unix or nil }. AirshipOpen's result info: { Money, Extra = { Kind = "Luck"|"WingPower"|"Pet", Amount?, Minutes?, Pet? }? , Crates }.

## Jobs
- Main chat: server, config, warp, safe landing, simulator, tests.
- Helper A (art): ship model in three looks, crate, dock at the hub, icon. Helper B (UI): AirshipScreen.
